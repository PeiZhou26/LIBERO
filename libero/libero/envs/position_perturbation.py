import copy

import libero.libero.envs.bddl_utils as BDDLUtils


DEFAULT_POSITION_PERTURBATION_CONFIG = {
    "enabled": False,
    "target_scope": "primary_only",
    "target_selection_rule": "goal_first_movable",
    "strength_mode": "relative_region",
    "strength": 1.0,
    "max_attempts": 200,
    "fallback_on_failure": True,
}


VALID_POSITION_TARGET_SCOPES = {"primary_only"}
VALID_POSITION_TARGET_SELECTION_RULES = {"goal_first_movable"}
VALID_POSITION_STRENGTH_MODES = {"relative_region"}


def normalize_position_perturbation_config(config):
    merged = copy.deepcopy(DEFAULT_POSITION_PERTURBATION_CONFIG)
    if config:
        merged.update(config)

    if merged["target_scope"] not in VALID_POSITION_TARGET_SCOPES:
        raise ValueError(
            f"Unsupported position perturbation target_scope: {merged['target_scope']}. "
            f"Expected one of {sorted(VALID_POSITION_TARGET_SCOPES)}."
        )

    if (
        merged["target_selection_rule"]
        not in VALID_POSITION_TARGET_SELECTION_RULES
    ):
        raise ValueError(
            "Unsupported position perturbation target_selection_rule: "
            f"{merged['target_selection_rule']}. Expected one of "
            f"{sorted(VALID_POSITION_TARGET_SELECTION_RULES)}."
        )

    if merged["strength_mode"] not in VALID_POSITION_STRENGTH_MODES:
        raise ValueError(
            f"Unsupported position perturbation strength_mode: {merged['strength_mode']}. "
            f"Expected one of {sorted(VALID_POSITION_STRENGTH_MODES)}."
        )

    merged["strength"] = float(merged["strength"])
    if merged["strength"] < 0:
        raise ValueError(
            f"Position perturbation strength must be non-negative, got {merged['strength']}."
        )

    merged["max_attempts"] = int(merged["max_attempts"])
    if merged["max_attempts"] <= 0:
        raise ValueError(
            "Position perturbation max_attempts must be positive, "
            f"got {merged['max_attempts']}."
        )

    merged["fallback_on_failure"] = bool(merged["fallback_on_failure"])
    merged["enabled"] = bool(merged["enabled"])

    return merged


def build_movable_instances(parsed_problem):
    movable_instances = set()
    for instance_names in parsed_problem.get("objects", {}).values():
        movable_instances.update(instance_names)
    return movable_instances


def build_initial_region_lookup(parsed_problem):
    regions = parsed_problem.get("regions", {})
    lookup = {}
    for state in parsed_problem.get("initial_state", []):
        if len(state) != 3:
            continue
        predicate_name = str(state[0]).lower()
        object_name = state[1]
        region_name = state[2]
        if predicate_name == "on" and region_name in regions:
            lookup[object_name] = region_name
    return lookup


def resolve_goal_subject_candidates(parsed_problem):
    movable_instances = build_movable_instances(parsed_problem)
    init_region_lookup = build_initial_region_lookup(parsed_problem)
    candidates = []
    seen = set()

    for state in parsed_problem.get("goal_state", []):
        if len(state) < 2:
            continue
        subject_name = state[1]
        if (
            subject_name in movable_instances
            and subject_name in init_region_lookup
            and subject_name not in seen
        ):
            candidates.append(subject_name)
            seen.add(subject_name)

    return candidates


def resolve_position_perturbation_targets(parsed_problem, config):
    normalized_config = normalize_position_perturbation_config(config)
    init_region_lookup = build_initial_region_lookup(parsed_problem)

    if not normalized_config["enabled"]:
        return {
            "enabled": False,
            "supported": False,
            "reason": "disabled",
            "target_names": [],
            "primary_target_name": None,
            "init_region_by_object": init_region_lookup,
        }

    target_names = []
    if (
        normalized_config["target_scope"] == "primary_only"
        and normalized_config["target_selection_rule"] == "goal_first_movable"
    ):
        candidates = resolve_goal_subject_candidates(parsed_problem)
        if candidates:
            target_names = [candidates[0]]

    return {
        "enabled": normalized_config["enabled"],
        "supported": bool(target_names),
        "reason": (
            "matched"
            if target_names
            else "no_goal_subject_with_workspace_init_region"
        ),
        "target_names": target_names,
        "primary_target_name": target_names[0] if target_names else None,
        "init_region_by_object": init_region_lookup,
    }


def resolve_position_perturbation_from_bddl(problem_path, config):
    parsed_problem = BDDLUtils.robosuite_parse_problem(problem_path)
    return resolve_position_perturbation_targets(parsed_problem, config)
