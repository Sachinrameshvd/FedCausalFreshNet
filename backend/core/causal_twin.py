import pandas as pd
import numpy as np
import dowhy 
from backend.db.database import SessionLocal, Item

def generate_historical_data(item_name, n_samples=200):
    """
    Generates mock historical data for a specific item type.
    Simulates how humidity, zone, and vendor affect shelf life.
    """
    np.random.seed(42)
    
    # Base shelf life varies by item (simulated)
    base_life = 5 if "Tomato" in item_name else 4
    
    zones = ['front', 'middle', 'back']
    vendors = ['street', 'supermarket']
    
    data = pd.DataFrame({
        'zone': np.random.choice(zones, n_samples),
        'humidity': np.random.uniform(70, 95, n_samples),
        'vendor': np.random.choice(vendors, n_samples),
    })
    
    # Define causal relationships
    # 1. Back zone (2) adds +2 days, Front (0) subtracts -1
    zone_effect = data['zone'].map({'front': -1, 'middle': 0, 'back': 2})
    
    # 2. High humidity (>85) reduces life by 1.5 days
    humidity_effect = np.where(data['humidity'] > 85, -1.5, 0)
    
    # 3. Street vendors (-1 day) vs Supermarket (0)
    vendor_effect = data['zone'].map({'street': -1, 'supermarket': 0}).fillna(0)
    
    # 4. Noise
    noise = np.random.normal(0, 0.5, n_samples)
    
    data['shelf_life'] = base_life + zone_effect + humidity_effect + vendor_effect + noise
    data['shelf_life'] = data['shelf_life'].clip(lower=1)
    
    return data

def run_causal_analysis(item_name, target_zone, historical_data=None):
    """
    Simulates the causal effect of moving an item to a different zone.
    Uses DoWhy to estimate the treatment effect on shelf life.
    """
    if historical_data is None:
        data = generate_historical_data(item_name)
    else:
        data = historical_data

    # Pre-encoding for DoWhy
    data['zone_encoded'] = data['zone'].map({'front': 0, 'middle': 1, 'back': 2})
    data['vendor_encoded'] = data['vendor'].map({'street': 0, 'supermarket': 1})

    # Define the causal graph
    # We assume humidity and vendor are confounders (common causes)
    model = dowhy.CausalModel(
        data=data,
        treatment='zone_encoded',
        outcome='shelf_life',
        common_causes=['humidity', 'vendor_encoded']
    )

    # Identification
    identified_estimand = model.identify_effect(proceed_when_unidentifiable=True)
    
    # Estimation
    # Using linear regression to estimate the effect of zone on shelf life
    estimate = model.estimate_effect(
        identified_estimand, 
        method_name="backdoor.linear_regression",
        test_significance=True
    )
    
    return estimate.value

def get_cleaning_advice(vendor_type, category):
    if vendor_type == 'street':
        if category in ['Vegetable', 'Greens']:
            return "Street vendor produce detected. Soak in water with 1 tsp baking soda for 10 mins to remove pesticides."
        return "Rinse thoroughly with cold water."
    else:
        return "Supermarket produce. Standard rinse is sufficient."
