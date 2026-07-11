import { renderRecipeCard } from './recipe-card.js';

const generateBtn = document.getElementById('generate-btn');
const errorBanner = document.getElementById('error-banner');
const loading = document.getElementById('loading');
const loadingText = document.getElementById('loading-text');
const result = document.getElementById('result');

const LOADING_MESSAGES = [
  'Cooking up a recipe…',
  'Preheating the imagination…',
  'Chopping up some ideas…',
  'Simmering something tasty…',
  'Stirring the pot…',
  'Whisking up a recipe…',
  'Tossing ingredients together…',
  'Seasoning to taste…',
  'Plating things up…',
  'Turning up the heat…',
  'Letting the flavors develop…',
  'Consulting the cookbook…',
];

function pickLoadingMessage() {
  return LOADING_MESSAGES[Math.floor(Math.random() * LOADING_MESSAGES.length)];
}

generateBtn.addEventListener('click', async () => {
  const mealType = document.querySelector('input[name="meal_type"]:checked').value;
  const cuisine = document.getElementById('cuisine-select').value || null;
  const protein = document.getElementById('protein-select').value || null;
  const cookingStyle = document.getElementById('style-select').value || null;
  errorBanner.hidden = true;
  loading.hidden = false;
  generateBtn.disabled = true;
  result.innerHTML = '';

  loadingText.textContent = pickLoadingMessage();

  try {
    const response = await fetch('/api/recipes/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        meal_type: mealType,
        cuisine,
        protein,
        cooking_style: cookingStyle,
      }),
    });
    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      throw new Error(body.detail || 'Failed to generate a recipe.');
    }
    const recipe = await response.json();
    renderRecipeCard(recipe, result, { saved: false });
  } catch (err) {
    errorBanner.textContent = err.message;
    errorBanner.hidden = false;
  } finally {
    loading.hidden = true;
    generateBtn.disabled = false;
  }
});
