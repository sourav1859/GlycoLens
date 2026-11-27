"""Explicit gold projections. No customer, pricing or health columns are exported."""

from dataclasses import dataclass

CTE = """WITH r AS (SELECT id FROM gold.recipes WHERE display_status='user_ready' AND created_by_user_id IS NULL),
p AS (SELECT id FROM gold.products WHERE display_status='user_ready' AND soft_deleted_at IS NULL),
i AS (SELECT id FROM gold.ingredients WHERE display_status='user_ready') """
CORE_CODES = "('calories-energy','total-carbohydrates','protein','total-fat','dietary-fiber')"


@dataclass(frozen=True)
class Dataset:
    name: str
    columns: str
    selection: str = ""
    key: tuple[str, ...] = ("id",)

    @property
    def sql(self):
        return (
            CTE
            + "SELECT "
            + ",".join("t." + field for field in self.columns.split(","))
            + " FROM gold."
            + self.name
            + " t "
            + self.selection
        )


DATASETS = (
    Dataset(
        "recipes",
        "id,title,description,cuisine_id,meal_type,difficulty,prep_time_minutes,cook_time_minutes,total_time_minutes,servings,instructions,image_url,source_url,source_type,display_status,updated_at",
        "JOIN r ON r.id=t.id",
    ),
    Dataset(
        "recipe_ingredients",
        "id,recipe_id,ingredient_id,product_id,quantity,unit,quantity_normalized_g,ingredient_order,preparation_note,is_optional,preferred_type_of_ingredient,updated_at",
        "JOIN r ON r.id=t.recipe_id",
    ),
    Dataset(
        "recipe_nutrition_profiles",
        "id,recipe_id,per_basis,serving_size_g,servings,calories,total_carbs_g,protein_g,total_fat_g,dietary_fiber_g,data_source,updated_at",
        "JOIN r ON r.id=t.recipe_id",
    ),
    Dataset(
        "ingredients",
        "id,name,common_names,category,ingredient_type,usda_fdc_id,calories,total_carbs_g,protein_g,total_fat_g,dietary_fiber_g,display_status,updated_at",
        "JOIN i ON i.id=t.id",
    ),
    Dataset(
        "products",
        "id,name,brand,description,gtin,normalized_gtin,serving_size,serving_size_g,package_weight_g,servings_per_container,calories,total_carbs_g,protein_g,total_fat_g,dietary_fiber_g,image_url,product_url,source_system,display_status,status,updated_at",
        "JOIN p ON p.id=t.id",
    ),
    Dataset(
        "product_ingredients",
        "id,product_id,ingredient_id,ingredient_order,quantity,unit,quantity_normalized_g,preparation_note,preferred_type_of_ingredient,updated_at",
        "JOIN p ON p.id=t.product_id",
    ),
    Dataset(
        "nutrition_facts",
        "id,entity_type,entity_id,nutrient_id,amount,unit,per_amount,per_amount_grams,data_source,confidence_score,measurement_date,updated_at",
        "JOIN gold.nutrition_definitions d ON d.id=t.nutrient_id WHERE d.nutrient_code IN "
        + CORE_CODES
        + " AND ((t.entity_type='recipe' AND t.entity_id IN(SELECT id FROM r)) OR (t.entity_type='product' AND t.entity_id IN(SELECT id FROM p)) OR (t.entity_type='ingredient' AND t.entity_id IN(SELECT id FROM i)))",
    ),
    Dataset(
        "data_lineage",
        "id,entity_type,entity_id,source_system,ingested_at,processed_at",
        "WHERE (t.entity_type='recipes' AND t.entity_id IN(SELECT id FROM r)) OR (t.entity_type='products' AND t.entity_id IN(SELECT id FROM p)) OR (t.entity_type='ingredients' AND t.entity_id IN(SELECT id FROM i))",
    ),
    Dataset("cuisines", "id,code,name,region,country,parent_cuisine_id,description"),
    Dataset("nutrition_definitions", "id,nutrient_name,nutrient_code,usda_nutrient_id,unit_name"),
    Dataset("product_categories", "id,slug,name,description,sort_order,is_active"),
    Dataset(
        "product_category_mapping",
        "product_id,category_id,method,confidence,updated_at",
        "JOIN p ON p.id=t.product_id",
        ("product_id", "category_id"),
    ),
    Dataset(
        "unit_conversions",
        "id,from_unit,to_unit,factor,ingredient_id,unit_category,aliases,system,is_approximate,source",
    ),
    Dataset(
        "ingredient_measures",
        "id,ingredient_id,name_pattern,food_form,density_g_per_ml,piece_grams,piece_label,piece_size,piece_sane_max,priority,source,is_approximate,is_active",
        "WHERE t.is_active",
    ),
)

BY_NAME = {dataset.name: dataset for dataset in DATASETS}
