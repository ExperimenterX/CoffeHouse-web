from decimal import Decimal

from sqlalchemy.orm import Session

from app.db.models.models import Inventory, MenuItem, Recipe, RecipeIngredient
from app.services import promotions
from app.services.common import get_or_404, shop_now


def recipes_by_item(db: Session) -> dict[str, list[tuple[str, Decimal, Decimal]]]:
    """item -> [(ingredient, quantity per unit sold, stock)] in a single query."""
    found: dict[str, list] = {}
    query = (
        db.query(Recipe.recipe_name, RecipeIngredient.inventory_name, RecipeIngredient.quantity,
                 Inventory.stock_quantity)
        .join(RecipeIngredient, RecipeIngredient.recipe_id == Recipe.recipe_id)
        .join(Inventory, Inventory.name == RecipeIngredient.inventory_name)
    )
    for item, ingredient, quantity, stock in query:
        found.setdefault(item, []).append((ingredient, quantity, stock))
    return found


def list_menu(db: Session, gluten_free: bool = False) -> list[dict]:
    query = db.query(MenuItem)
    if gluten_free:
        query = query.filter(MenuItem.is_gluten_free)  # matches the partial index
    deals = promotions.best_by_item(db, shop_now())
    recipes = recipes_by_item(db)
    menu = []
    for item in query.order_by(MenuItem.name):
        promo = deals.get(item.name)
        ingredients = recipes.get(item.name, [])
        menu.append({
            "name": item.name,
            "type": item.type,
            "size": item.size,
            "price": float(item.price),
            "hot_or_cold": item.hot_or_cold,
            "is_gluten_free": item.is_gluten_free,
            "is_vegan": item.is_vegan,
            "contains_dairy": item.contains_dairy,
            "available": bool(ingredients) and all(stock >= qty for _, qty, stock in ingredients),
            "promotion": promo.description if promo else None,
            "discounted_price": float(item.price - promotions.line_discount(item.price, 1, promo)),
        })
    return menu


def set_dietary(db: Session, name: str, data: dict) -> dict:
    item = get_or_404(db, MenuItem, name, "Menu item")
    for key, value in data.items():
        setattr(item, key, value)
    db.commit()
    return {"name": item.name, **data}
