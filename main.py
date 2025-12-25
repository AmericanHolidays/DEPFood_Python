# main.py
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, DateTime, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

# --- Database setup ---
# Adjust DRIVER, SERVER, DATABASE, UID, PWD to your environment
DATABASE_URL = (
    "mssql+pyodbc://deposer:deposer@localhost/DEPFoodDB?driver=ODBC+Driver+17+for+SQL+Server"
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- Model ---
class Recipe(Base):
    __tablename__ = "Recipes"

    RecipeID = Column(Integer, primary_key=True, index=True)
    Name = Column(String(200), nullable=False)
    Ingredients = Column(String, nullable=False)
    Steps = Column(String, nullable=False)
    Category = Column(String(100))
    CreatedAt = Column(DateTime, server_default=func.now())

# --- FastAPI app ---
app = FastAPI()

# Dependency for DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- CRUD + Search Endpoints ---

@app.post("/recipes/")
def create_recipe(recipe: dict, db: Session = Depends(get_db)):
    new_recipe = Recipe(**recipe)
    db.add(new_recipe)
    db.commit()
    db.refresh(new_recipe)
    return new_recipe

@app.get("/recipes/")
def list_recipes(search: str = None, db: Session = Depends(get_db)):
    query = db.query(Recipe)
    if search:
        query = query.filter(Recipe.Name.contains(search))
    return query.all()

@app.get("/recipes/{recipe_id}")
def get_recipe(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.query(Recipe).get(recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe

@app.put("/recipes/{recipe_id}")
def update_recipe(recipe_id: int, recipe_data: dict, db: Session = Depends(get_db)):
    recipe = db.query(Recipe).get(recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    for key, value in recipe_data.items():
        setattr(recipe, key, value)
    db.commit()
    db.refresh(recipe)
    return recipe

@app.delete("/recipes/{recipe_id}")
def delete_recipe(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.query(Recipe).get(recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    db.delete(recipe)
    db.commit()
    return {"detail": "Recipe deleted"}
