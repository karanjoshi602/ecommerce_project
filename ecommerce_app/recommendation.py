import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .models import Product

def get_recommendations(product_id, num_recommendations=3):
    
    products = list(Product.objects.all())

    
    product_data = pd.DataFrame([{
        "id": product.id,
        "name": product.name,
        "description": product.description,
        "price": product.price
    } for product in products])

    
    if product_id not in product_data["id"].values:
        return []

    
    product_data["features"] = product_data["description"] + " " + product_data["price"].astype(str)

    
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(product_data["features"])

    
    similarity_matrix = cosine_similarity(tfidf_matrix, tfidf_matrix)

    product_index = product_data.index[product_data["id"] == product_id][0]

    
    similar_indices = np.argsort(-similarity_matrix[product_index])[1:num_recommendations + 1]

    
    recommended_product_ids = product_data.iloc[similar_indices]["id"].tolist()
    return Product.objects.filter(id__in=recommended_product_ids)
