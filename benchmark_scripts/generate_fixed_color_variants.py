#!/usr/bin/env python3
import argparse
import importlib.util
import shutil
import xml.etree.ElementTree as ET

from pathlib import Path

import numpy as np
from PIL import Image


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
ASSETS_ROOT = REPO_ROOT / "libero/libero/assets"
SPECS_PATH = REPO_ROOT / "libero/libero/envs/visual_perturbation_specs.py"


def load_specs_module():
    spec = importlib.util.spec_from_file_location("visual_perturbation_specs", SPECS_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def tint_texture(image_path, target_rgb, blend_strength):
    image = Image.open(image_path).convert("RGBA")
    image_np = np.asarray(image).astype(np.float32)

    rgb = image_np[..., :3]
    alpha = image_np[..., 3:]
    luminance = (
        0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    ) / 255.0
    target = np.asarray(target_rgb, dtype=np.float32)
    tinted = luminance[..., None] * target[None, None, :]
    output_rgb = (1.0 - blend_strength) * rgb + blend_strength * tinted
    output = np.concatenate([np.clip(output_rgb, 0.0, 255.0), alpha], axis=-1)

    Image.fromarray(output.astype(np.uint8), mode="RGBA").save(image_path)


def rename_asset_names(root, suffix):
    name_mapping = {}
    asset = root.find("asset")
    if asset is None:
        return

    for tag in ("texture", "material", "mesh"):
        for elem in asset.findall(tag):
            name = elem.get("name")
            if not name or name in name_mapping:
                continue
            name_mapping[name] = f"{name}_{suffix}"
            elem.set("name", name_mapping[name])

    for elem in root.iter():
        for attr in ("texture", "material", "mesh"):
            current_value = elem.get(attr)
            if current_value in name_mapping:
                elem.set(attr, name_mapping[current_value])

    model_name = root.get("model")
    if model_name:
        root.set("model", f"{model_name}_{suffix}")


def collect_texture_paths(root):
    asset = root.find("asset")
    if asset is None:
        return []

    texture_paths = []
    for texture_elem in asset.findall("texture"):
        texture_file = texture_elem.get("file")
        if texture_file:
            texture_paths.append(texture_file)
    return texture_paths


def generate_directory_asset_variant(spec):
    family_dir = ASSETS_ROOT / spec["asset_family"]
    source_dir = family_dir / spec["source_obj_name"]
    variant_dir = family_dir / spec["variant_obj_name"]

    if variant_dir.exists():
        shutil.rmtree(variant_dir)
    shutil.copytree(source_dir, variant_dir)

    source_xml = variant_dir / f"{spec['source_obj_name']}.xml"
    variant_xml = variant_dir / f"{spec['variant_obj_name']}.xml"
    if variant_xml.exists():
        variant_xml.unlink()
    source_xml.rename(variant_xml)

    tree = ET.parse(variant_xml)
    root = tree.getroot()
    rename_asset_names(root, spec["variant_obj_name"])
    tree.write(variant_xml, encoding="utf-8")

    for texture_relpath in collect_texture_paths(root):
        tint_texture(
            variant_dir / texture_relpath,
            spec["target_rgb"],
            spec["blend_strength"],
        )


def generate_articulated_asset_variant(spec):
    family_dir = ASSETS_ROOT / spec["asset_family"]
    source_resource_dir = family_dir / spec["source_obj_name"]
    variant_resource_dir = family_dir / spec["variant_obj_name"]
    source_xml = family_dir / f"{spec['source_obj_name']}.xml"
    variant_xml = family_dir / f"{spec['variant_obj_name']}.xml"

    if variant_resource_dir.exists():
        shutil.rmtree(variant_resource_dir)
    shutil.copytree(source_resource_dir, variant_resource_dir)
    if variant_xml.exists():
        variant_xml.unlink()
    shutil.copy2(source_xml, variant_xml)

    tree = ET.parse(variant_xml)
    root = tree.getroot()
    rename_asset_names(root, spec["variant_obj_name"])

    source_prefix = f"{spec['source_obj_name']}/"
    variant_prefix = f"{spec['variant_obj_name']}/"
    for elem in root.iter():
        file_value = elem.get("file")
        if file_value and file_value.startswith(source_prefix):
            elem.set("file", variant_prefix + file_value[len(source_prefix) :])

    tree.write(variant_xml, encoding="utf-8")

    for texture_relpath in collect_texture_paths(root):
        tint_texture(
            family_dir / texture_relpath,
            spec["target_rgb"],
            spec["blend_strength"],
        )


def generate_variant_assets(categories):
    specs_module = load_specs_module()
    specs = specs_module.FIXED_COLOR_V1_SPECS

    for category_name in categories:
        spec = specs[category_name]
        if spec["asset_family"] == "articulated_objects":
            generate_articulated_asset_variant(spec)
        else:
            generate_directory_asset_variant(spec)
        print(f"Generated {spec['variant_obj_name']}")


def main():
    specs_module = load_specs_module()
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--categories",
        nargs="*",
        default=sorted(specs_module.FIXED_COLOR_V1_SPECS.keys()),
        help="Subset of categories to generate. Defaults to all fixed_color_v1 specs.",
    )
    args = parser.parse_args()

    generate_variant_assets(args.categories)


if __name__ == "__main__":
    main()
