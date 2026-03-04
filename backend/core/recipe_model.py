import os
import pandas as pd
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

class RecipeGenerator:
    def __init__(self, model_path=None, csv_path=None, embedding_path=None):
        self.model_path = model_path or 'all-mpnet-base-v2'  # 768-dim model
        self.csv_path = csv_path or os.path.join('model', 'recipies.csv')
        self.embedding_path = embedding_path or os.path.join('model', 'recipe_embeddings.npy')
        
        self.df = None
        self.index = None
        self.encoder = None
        
        self.load_resources()

    def load_resources(self):
        """Load CSV, embeddings, and initialize FAISS index."""
        try:
            print(f"Loading CSV from {self.csv_path}...")
            self.df = pd.read_csv(self.csv_path)
            
            print(f"Loading embeddings from {self.embedding_path}...")
            embeddings = np.load(self.embedding_path).astype('float32')
            
            # Match CSV with embeddings if there's a size discrepancy
            if len(self.df) > len(embeddings):
                print(f"Warning: CSV has {len(self.df)} rows, but embeddings have {len(embeddings)}. Truncating CSV.")
                self.df = self.df.iloc[:len(embeddings)]
            elif len(embeddings) > len(self.df):
                print(f"Warning: Embeddings have {len(embeddings)} rows, but CSV has {len(self.df)}. Truncating embeddings.")
                embeddings = embeddings[:len(self.df)]

            # Initialize FAISS
            dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatL2(dimension)
            self.index.add(embeddings)
            
            print(f"Loading SentenceTransformer model {self.model_path}...")
            self.encoder = SentenceTransformer(self.model_path)
            print("Recipe Model loaded successfully.")
            
        except Exception as e:
            print(f"Error loading recipe model resources: {e}")

    def generate(self, inventory):
        """
        Search for recipes matching the inventory ingredients.
        Input: List of item dictionaries with 'name' key.
        """
        if self.index is None or self.df is None or self.encoder is None:
            return "### Local Model Error\n\nModel or data not loaded properly. Please check backend logs."

        # Create query from inventory
        ingredients = [i['name'] for i in inventory]
        query = ", ".join(ingredients)
        
        # Encode query and search
        query_vector = self.encoder.encode([query]).astype('float32')
        k = 3  # Number of recipes to suggest
        distances, indices = self.index.search(query_vector, k)
        
        # Format results
        markdown = f"### Top {k} Recipes for your Ingredients\n\n"
        markdown += f"*Based on: {query}*\n\n---\n"
        
        for idx in indices[0]:
            if idx == -1: continue
            row = self.df.iloc[idx]
            name = row.get('TranslatedRecipeName', 'Unknown Recipe')
            ingredients_list = row.get('TranslatedIngredients', 'No ingredients listed')
            instructions = row.get('TranslatedInstructions', 'No instructions provided')
            time = row.get('TotalTimeInMins', 'Unknown')
            cuisine = row.get('Cuisine', 'Unknown')
            
            markdown += f"#### {name}\n"
            markdown += f"**Cuisine:** {cuisine} | **Time:** {time} mins\n\n"
            markdown += f"**Ingredients:**\n{ingredients_list}\n\n"
            markdown += f"**Instructions:**\n{instructions[:500]}..." # Truncate if too long
            markdown += "\n\n---\n"
            
        return markdown

# Singleton instance
generator = RecipeGenerator()
