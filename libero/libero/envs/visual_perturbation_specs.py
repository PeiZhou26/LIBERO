COLOR_WORDS = frozenset(
    {
        "black",
        "white",
        "red",
        "green",
        "blue",
        "yellow",
        "brown",
        "orange",
        "pink",
        "purple",
        "gray",
        "grey",
    }
)


DEFAULT_VISUAL_PERTURBATION_CONFIG = {
    "enabled": False,
    "mode": "both",
    "variant_set": "fixed_color_v1",
    "filtered_subset_only": True,
    "exclude_color_language": True,
}


FIXED_COLOR_V1_SPECS = {
    "wooden_cabinet": {
        "asset_family": "articulated_objects",
        "source_obj_name": "wooden_cabinet",
        "variant_obj_name": "wooden_cabinet_fixed_color_v1",
        "target_rgb": [103, 132, 154],
        "blend_strength": 0.72,
    },
    "flat_stove": {
        "asset_family": "articulated_objects",
        "source_obj_name": "flat_stove",
        "variant_obj_name": "flat_stove_fixed_color_v1",
        "target_rgb": [156, 126, 96],
        "blend_strength": 0.68,
    },
    "desk_caddy": {
        "asset_family": "turbosquid_objects",
        "source_obj_name": "desk_caddy",
        "variant_obj_name": "desk_caddy_fixed_color_v1",
        "target_rgb": [86, 146, 136],
        "blend_strength": 0.74,
    },
    "akita_black_bowl": {
        "asset_family": "stable_scanned_objects",
        "source_obj_name": "akita_black_bowl",
        "variant_obj_name": "akita_black_bowl_fixed_color_v1",
        "target_rgb": [117, 166, 171],
        "blend_strength": 0.82,
    },
    "chefmate_8_frypan": {
        "asset_family": "stable_scanned_objects",
        "source_obj_name": "chefmate_8_frypan",
        "variant_obj_name": "chefmate_8_frypan_fixed_color_v1",
        "target_rgb": [175, 126, 91],
        "blend_strength": 0.68,
    },
    "black_book": {
        "asset_family": "turbosquid_objects",
        "source_obj_name": "black_book",
        "variant_obj_name": "black_book_fixed_color_v1",
        "target_rgb": [105, 146, 98],
        "blend_strength": 0.8,
    },
    "red_coffee_mug": {
        "asset_family": "turbosquid_objects",
        "source_obj_name": "red_coffee_mug",
        "variant_obj_name": "red_coffee_mug_fixed_color_v1",
        "target_rgb": [86, 139, 181],
        "blend_strength": 0.8,
    },
    "cream_cheese": {
        "asset_family": "stable_hope_objects",
        "source_obj_name": "cream_cheese",
        "variant_obj_name": "cream_cheese_fixed_color_v1",
        "target_rgb": [214, 158, 134],
        "blend_strength": 0.72,
    },
    "ketchup": {
        "asset_family": "stable_hope_objects",
        "source_obj_name": "ketchup",
        "variant_obj_name": "ketchup_fixed_color_v1",
        "target_rgb": [88, 152, 148],
        "blend_strength": 0.74,
    },
    "tomato_sauce": {
        "asset_family": "stable_hope_objects",
        "source_obj_name": "tomato_sauce",
        "variant_obj_name": "tomato_sauce_fixed_color_v1",
        "target_rgb": [190, 156, 92],
        "blend_strength": 0.72,
    },
    "alphabet_soup": {
        "asset_family": "stable_hope_objects",
        "source_obj_name": "alphabet_soup",
        "variant_obj_name": "alphabet_soup_fixed_color_v1",
        "target_rgb": [101, 133, 178],
        "blend_strength": 0.74,
    },
    "butter": {
        "asset_family": "stable_hope_objects",
        "source_obj_name": "butter",
        "variant_obj_name": "butter_fixed_color_v1",
        "target_rgb": [124, 167, 111],
        "blend_strength": 0.74,
    },
    "plate": {
        "asset_family": "stable_scanned_objects",
        "source_obj_name": "plate",
        "variant_obj_name": "plate_fixed_color_v1",
        "target_rgb": [180, 171, 147],
        "blend_strength": 0.62,
    },
    "moka_pot": {
        "asset_family": "turbosquid_objects",
        "source_obj_name": "moka_pot",
        "variant_obj_name": "moka_pot_fixed_color_v1",
        "target_rgb": [134, 103, 96],
        "blend_strength": 0.66,
    },
    "basket": {
        "asset_family": "stable_scanned_objects",
        "source_obj_name": "basket",
        "variant_obj_name": "basket_fixed_color_v1",
        "target_rgb": [108, 146, 128],
        "blend_strength": 0.72,
    },
    "wooden_tray": {
        "asset_family": "turbosquid_objects",
        "source_obj_name": "wooden_tray",
        "variant_obj_name": "wooden_tray_fixed_color_v1",
        "target_rgb": [123, 113, 82],
        "blend_strength": 0.66,
    },
}


VARIANT_SET_SPECS = {
    "fixed_color_v1": FIXED_COLOR_V1_SPECS,
}
