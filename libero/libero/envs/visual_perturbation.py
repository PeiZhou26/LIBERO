import copy
import re

import libero.libero.envs.bddl_utils as BDDLUtils

from libero.libero.envs.visual_perturbation_specs import (
    COLOR_WORDS,
    DEFAULT_VISUAL_PERTURBATION_CONFIG,
    VARIANT_SET_SPECS,
)


VALID_VISUAL_PERTURBATION_MODES = {"ooi_only", "distractor_only", "both"}


def normalize_language_instruction(language_instruction):
    if isinstance(language_instruction, list):
        return " ".join(language_instruction)
    return language_instruction or ""


def normalize_visual_perturbation_config(config):
    merged = copy.deepcopy(DEFAULT_VISUAL_PERTURBATION_CONFIG)
    if config:
        merged.update(config)

    if merged["mode"] not in VALID_VISUAL_PERTURBATION_MODES:
        raise ValueError(
            f"Unsupported visual perturbation mode: {merged['mode']}. "
            f"Expected one of {sorted(VALID_VISUAL_PERTURBATION_MODES)}."
        )

    if merged["variant_set"] not in VARIANT_SET_SPECS:
        raise ValueError(
            f"Unsupported visual perturbation variant_set: {merged['variant_set']}. "
            f"Expected one of {sorted(VARIANT_SET_SPECS.keys())}."
        )

    return merged


def instruction_has_explicit_color(language_instruction):
    language = normalize_language_instruction(language_instruction).lower()
    words = set(re.findall(r"[a-z]+", language))
    return bool(words & COLOR_WORDS)


def build_instance_category_maps(parsed_problem):
    movable_instances = {}
    fixture_instances = {}

    for category_name, instance_names in parsed_problem.get("objects", {}).items():
        for instance_name in instance_names:
            movable_instances[instance_name] = category_name

    for category_name, instance_names in parsed_problem.get("fixtures", {}).items():
        for instance_name in instance_names:
            fixture_instances[instance_name] = category_name

    instance_to_category = {}
    instance_to_category.update(movable_instances)
    instance_to_category.update(fixture_instances)

    return movable_instances, fixture_instances, instance_to_category


def resolve_visual_perturbation_targets(parsed_problem, config):
    normalized_config = normalize_visual_perturbation_config(config)
    variant_specs = VARIANT_SET_SPECS[normalized_config["variant_set"]]

    language = normalize_language_instruction(
        parsed_problem.get("language_instruction", "")
    )
    if not normalized_config["enabled"]:
        return {
            "enabled": False,
            "language": language,
            "target_names": set(),
            "target_categories": set(),
            "instance_to_category": {},
            "reason": "disabled",
        }

    if normalized_config["exclude_color_language"] and instruction_has_explicit_color(
        language
    ):
        return {
            "enabled": False,
            "language": language,
            "target_names": set(),
            "target_categories": set(),
            "instance_to_category": {},
            "reason": "color_language",
        }

    movable_instances, fixture_instances, instance_to_category = (
        build_instance_category_maps(parsed_problem)
    )
    obj_of_interest = set(parsed_problem.get("obj_of_interest", []))

    selected_names = set()
    if normalized_config["mode"] in {"ooi_only", "both"}:
        selected_names |= obj_of_interest & set(instance_to_category.keys())
    if normalized_config["mode"] in {"distractor_only", "both"}:
        selected_names |= set(movable_instances.keys()) - obj_of_interest

    target_names = {
        instance_name
        for instance_name in selected_names
        if instance_to_category.get(instance_name) in variant_specs
    }
    target_categories = {
        instance_to_category[instance_name] for instance_name in target_names
    }

    return {
        "enabled": bool(target_names),
        "language": language,
        "target_names": target_names,
        "target_categories": target_categories,
        "instance_to_category": instance_to_category,
        "reason": "matched" if target_names else "no_supported_targets",
    }


def get_visual_variant_obj_name(category_name, config):
    normalized_config = normalize_visual_perturbation_config(config)
    variant_spec = VARIANT_SET_SPECS[normalized_config["variant_set"]].get(category_name)
    if variant_spec is None:
        return None
    return variant_spec["variant_obj_name"]


def resolve_visual_perturbation_from_bddl(problem_path, config):
    parsed_problem = BDDLUtils.robosuite_parse_problem(problem_path)
    return resolve_visual_perturbation_targets(parsed_problem, config)
