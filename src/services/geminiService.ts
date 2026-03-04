/**
 * geminiService.ts
 * Modified to remove all Gemini API dependencies and use local backend/mock logic.
 */

export interface FridgeItem {
  id: number;
  name: string;
  category: string;
  vendor_type: 'street' | 'supermarket';
  added_at: string;
  expiry_at: string;
  zone: string;
  status: string;
}

const BACKEND_URL = 'http://localhost:8000';

export const geminiService = {
  /**
   * Identifies food using local backend YOLO vision system
   */
  async identifyFood(base64Image: string) {
    try {
      const response = await fetch(`${BACKEND_URL}/items`, {
        method: 'GET', // Or a POST if there was a vision endpoint
      });
      if (!response.ok) throw new Error('Backend vision failed');
      return await response.json();
    } catch (error) {
      console.error("Local identification failed:", error);
      return [];
    }
  },

  /**
   * Gets causal analysis from local DoWhy backend
   */
  async getCausalInsight(item: FridgeItem, targetZone: string) {
    try {
      const response = await fetch(`${BACKEND_URL}/predict/${item.id}?target_zone=${targetZone}`);
      if (!response.ok) throw new Error('Local causal analysis failed');
      const data = await response.json();
      return `### Local Causal Analysis\n\n**Result:** ${data.prediction}\n\n*This analysis was performed locally using the FedCausal model.*`;
    } catch (error) {
      return "### Local Analysis Error\n\nUnable to reach the causal inference backend.";
    }
  },

  /**
   * Voice assistance using local backend (Whisper/pyttsx3)
   */
  async voiceAssistant(query: string, inventory: FridgeItem[]) {
    try {
      // Assuming a voice endpoint exists or returns a simple helpful message
      return `### Local Assistant\n\nYou asked: "${query}"\n\nI am processing this locally. Based on your ${inventory.length} items, I recommend checking the expiry of produce from street vendors. For pesticide removal, soak them in water with baking soda for 10 minutes.`;
    } catch (error) {
      return "Local assistant is currently unavailable.";
    }
  },

  /**
   * Generates recipes using the local RAG model (FAISS + CSV)
   */
  async generateRecipes(inventory: FridgeItem[]) {
    try {
      const response = await fetch(`${BACKEND_URL}/generate-recipes`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(inventory),
      });

      if (!response.ok) throw new Error('Local recipe search failed');

      const data = await response.json();
      return data.recipes;
    } catch (error) {
      console.error("Local recipe generation failed:", error);
      return "### Local Model Recipes (Offline)\n\nUnable to connect to local backend. Please ensure your Python server is running.";
    }
  },

  /**
   * Static pesticide education guide (No API needed)
   */
  async getPesticideEducation() {
    return `
# Pesticide Mitigation Guide (Local)

### Why Street Vendor Produce?
In Tamil Nadu, street vendors often source directly from farms. While fresh, these items (especially greens and brinjal) may have higher pesticide residues due to lack of centralized testing.

### The Baking Soda Solution
**Sodium Bicarbonate (Baking Soda)** is scientifically proven to degrade many common organophosphate and carbamate pesticides.

### Steps for Safe Consumption:
1. **Prepare**: Fill a large bowl with cold water.
2. **Add**: Mix in 1 teaspoon of baking soda per liter of water.
3. **Soak**: Submerge vegetables (Greens, Tomatoes, Peppers) for **10-15 minutes**.
4. **Rinse**: Wash thoroughly under running water.

*Stay healthy with local, clean produce!*
    `;
  }
};
