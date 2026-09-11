const BASE_PATH = window.BASE_PATH || '';

export function scaleQuantity(quantity, baseServings, servings) {
  if (quantity == null) return null;
  return Math.round(quantity * (servings / baseServings) * 100) / 100;
}

export function formatQuantity(quantity) {
  if (quantity == null) return '';
  return parseFloat(quantity.toFixed(2)).toString();
}

function escapeHtml(value) {
  const div = document.createElement('div');
  div.textContent = value == null ? '' : String(value);
  return div.innerHTML;
}

function ingredientLine(ingredient, baseServings, servings) {
  const scaled = scaleQuantity(ingredient.quantity, baseServings, servings);
  const parts = [];
  if (scaled != null) {
    parts.push(escapeHtml(formatQuantity(scaled)));
    if (ingredient.unit) parts.push(escapeHtml(ingredient.unit));
  }
  parts.push(escapeHtml(ingredient.name));
  let line = parts.join(' ');
  if (ingredient.note) line += ` (${escapeHtml(ingredient.note)})`;
  return line;
}

export function renderRecipeCard(recipe, container, { saved = false, id = null } = {}) {
  const state = {
    servings: recipe.servings_base,
    mode: 'view', // 'view' | 'edit'
    draft: null, // {ingredients, instructions, notes} while mode === 'edit'
    saving: false,
  };

  container.innerHTML = '';
  const card = document.createElement('article');
  card.className = `recipe-card recipe-card--${recipe.meal_type}`;
  container.appendChild(card);

  function renderImageHtml() {
    const image = recipe.image || {};
    const url = image.url || `${BASE_PATH}/static/img/placeholder.svg`;
    let html = `<div class="recipe-image">
      <img src="${escapeHtml(url)}" alt="${escapeHtml(recipe.title)}">`;
    if (image.source === 'unsplash') {
      html += `<p class="attribution">Photo by
        <a href="${escapeHtml(image.photographer_url)}" target="_blank" rel="noopener">${escapeHtml(image.photographer_name)}</a>
        on <a href="${escapeHtml(image.unsplash_photo_url)}" target="_blank" rel="noopener">Unsplash</a></p>`;
    }
    html += `</div>`;
    return html;
  }

  function renderIngredientsHtml() {
    if (state.mode === 'edit') {
      const rows = state.draft.ingredients
        .map(
          (ing, i) => `
        <div class="edit-row" data-index="${i}">
          <input type="text" class="edit-input" data-field="name" placeholder="Ingredient" value="${escapeHtml(ing.name)}">
          <input type="number" step="any" class="edit-input edit-input--qty" data-field="quantity" placeholder="Qty" value="${ing.quantity ?? ''}">
          <input type="text" class="edit-input edit-input--unit" data-field="unit" placeholder="Unit" value="${escapeHtml(ing.unit ?? '')}">
          <input type="text" class="edit-input" data-field="note" placeholder="Note (e.g. to taste)" value="${escapeHtml(ing.note ?? '')}">
          <button type="button" class="remove-row-btn" data-remove-index="${i}" aria-label="Remove ingredient">&times;</button>
        </div>`
        )
        .join('');
      return `<div class="edit-list">${rows}</div><button type="button" class="add-row-btn" id="add-ingredient-btn">+ Add ingredient</button>`;
    }
    const items = recipe.ingredients
      .map((ingredient) => `<li>${ingredientLine(ingredient, recipe.servings_base, state.servings)}</li>`)
      .join('');
    return `<ul class="ingredient-list">${items}</ul>`;
  }

  function renderInstructionsHtml() {
    if (state.mode === 'edit') {
      const rows = state.draft.instructions
        .map(
          (step, i) => `
        <div class="edit-row" data-index="${i}">
          <span class="step-number">${i + 1}.</span>
          <textarea class="edit-input edit-input--step" data-field="step" rows="2" placeholder="Step description">${escapeHtml(step)}</textarea>
          <button type="button" class="remove-row-btn" data-remove-index="${i}" aria-label="Remove step">&times;</button>
        </div>`
        )
        .join('');
      return `<div class="edit-list">${rows}</div><button type="button" class="add-row-btn" id="add-instruction-btn">+ Add step</button>`;
    }
    const items = recipe.instructions.map((step) => `<li>${escapeHtml(step)}</li>`).join('');
    return `<ol class="instruction-list">${items}</ol>`;
  }

  function renderNotesHtml() {
    if (state.mode === 'edit') {
      return `<textarea id="notes-textarea" class="notes-textarea" rows="3" placeholder="Add your own notes or tweaks...">${escapeHtml(state.draft.notes)}</textarea>`;
    }
    const notes = (recipe.notes || '').trim();
    return notes
      ? `<p class="notes-text">${escapeHtml(recipe.notes)}</p>`
      : `<p class="notes-empty">No notes yet — click Edit Recipe to add some.</p>`;
  }

  function renderNutritionHtml() {
    if (!recipe.nutrition) return '';
    const n = recipe.nutrition;
    return `
      <p class="nutrition-line">${Math.round(n.calories)} cal &middot; ${Math.round(n.protein_grams)}g protein &middot; ${Math.round(n.carbs_grams)}g carbs &middot; ${Math.round(n.fat_grams)}g fat</p>
      <p class="nutrition-caption">Per serving as generated — adjusting servings above doesn't recalculate this.</p>
    `;
  }

  function renderTagsHtml() {
    if (!recipe.tags || !recipe.tags.length) return '';
    const pills = recipe.tags.map((tag) => `<span class="tag-pill">${escapeHtml(tag)}</span>`).join('');
    return `<div class="tag-list">${pills}</div>`;
  }

  function renderActionsHtml() {
    if (!saved) {
      return `<button type="button" class="save-btn" id="save-btn">Save Recipe</button>`;
    }
    if (state.mode === 'edit') {
      return `
        <button type="button" class="save-btn" id="save-edit-btn">Save Changes</button>
        <button type="button" class="cancel-btn" id="cancel-edit-btn">Cancel</button>
      `;
    }
    return `
      <button type="button" class="edit-btn" id="edit-btn">Edit Recipe</button>
      <button type="button" class="delete-btn" id="delete-btn">Delete Recipe</button>
    `;
  }

  function enterEditMode() {
    state.draft = {
      ingredients: structuredClone(recipe.ingredients),
      instructions: structuredClone(recipe.instructions),
      notes: recipe.notes || '',
    };
    state.mode = 'edit';
    render();
  }

  function cancelEdit() {
    state.mode = 'view';
    state.draft = null;
    render();
  }

  async function saveEdit() {
    if (state.saving) return;
    const statusEl = card.querySelector('#status-message');
    const trimmedIngredients = state.draft.ingredients.map((ing) => ({ ...ing, name: ing.name.trim() }));
    const trimmedInstructions = state.draft.instructions.map((step) => step.trim());
    if (trimmedIngredients.some((ing) => !ing.name) || trimmedInstructions.some((step) => !step)) {
      statusEl.textContent = 'Every ingredient needs a name and every step needs text — remove empty rows or fill them in.';
      return;
    }

    state.saving = true;
    const saveBtn = card.querySelector('#save-edit-btn');
    const cancelBtn = card.querySelector('#cancel-edit-btn');
    if (saveBtn) {
      saveBtn.disabled = true;
      saveBtn.textContent = 'Saving…';
    }
    if (cancelBtn) cancelBtn.disabled = true;
    statusEl.textContent = '';

    try {
      const response = await fetch(`${BASE_PATH}/api/recipes/${id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ingredients: trimmedIngredients,
          instructions: trimmedInstructions,
          notes: state.draft.notes,
        }),
      });
      if (!response.ok) throw new Error('Failed to save changes');
      const updated = await response.json();
      Object.assign(recipe, {
        ingredients: updated.ingredients,
        instructions: updated.instructions,
        notes: updated.notes,
      });
      state.mode = 'view';
      state.draft = null;
      render();
    } catch (err) {
      statusEl.textContent = 'Could not save changes. Please try again.';
    } finally {
      state.saving = false;
    }
  }

  function wireActions() {
    const statusEl = card.querySelector('#status-message');

    const saveBtn = card.querySelector('#save-btn');
    if (saveBtn) {
      saveBtn.addEventListener('click', async () => {
        saveBtn.disabled = true;
        saveBtn.textContent = 'Saving…';
        try {
          const response = await fetch(`${BASE_PATH}/api/recipes`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(recipe),
          });
          if (!response.ok) throw new Error('Failed to save recipe');
          const savedRecipe = await response.json();
          statusEl.innerHTML = `Saved! <a href="${BASE_PATH}/recipes/${savedRecipe.id}">View saved recipe</a>`;
          saveBtn.remove();
        } catch (err) {
          statusEl.textContent = 'Could not save recipe. Please try again.';
          saveBtn.disabled = false;
          saveBtn.textContent = 'Save Recipe';
        }
      });
    }

    const deleteBtn = card.querySelector('#delete-btn');
    if (deleteBtn) {
      deleteBtn.addEventListener('click', async () => {
        if (!window.confirm('Delete this saved recipe?')) return;
        const response = await fetch(`${BASE_PATH}/api/recipes/${id}`, { method: 'DELETE' });
        if (response.ok || response.status === 404) {
          window.location.href = `${BASE_PATH}/recipes`;
        } else {
          statusEl.textContent = 'Could not delete recipe. Please try again.';
        }
      });
    }

    const editBtn = card.querySelector('#edit-btn');
    if (editBtn) editBtn.addEventListener('click', enterEditMode);

    const saveEditBtn = card.querySelector('#save-edit-btn');
    if (saveEditBtn) saveEditBtn.addEventListener('click', saveEdit);

    const cancelEditBtn = card.querySelector('#cancel-edit-btn');
    if (cancelEditBtn) cancelEditBtn.addEventListener('click', cancelEdit);
  }

  function wireEditDelegation() {
    const ingredientsMount = card.querySelector('#ingredients-mount');
    const instructionsMount = card.querySelector('#instructions-mount');
    const notesMount = card.querySelector('#notes-mount');

    if (ingredientsMount) {
      ingredientsMount.addEventListener('input', (e) => {
        if (state.mode !== 'edit') return;
        const row = e.target.closest('[data-index]');
        const field = e.target.dataset.field;
        if (!row || !field) return;
        const index = Number(row.dataset.index);
        if (field === 'quantity') {
          state.draft.ingredients[index].quantity = e.target.value === '' ? null : parseFloat(e.target.value);
        } else {
          state.draft.ingredients[index][field] = e.target.value;
        }
      });
      ingredientsMount.addEventListener('click', (e) => {
        if (state.mode !== 'edit') return;
        if (e.target.id === 'add-ingredient-btn') {
          state.draft.ingredients.push({ name: '', quantity: null, unit: '', note: '' });
          ingredientsMount.innerHTML = renderIngredientsHtml();
          return;
        }
        const removeBtn = e.target.closest('[data-remove-index]');
        if (removeBtn) {
          state.draft.ingredients.splice(Number(removeBtn.dataset.removeIndex), 1);
          ingredientsMount.innerHTML = renderIngredientsHtml();
        }
      });
    }

    if (instructionsMount) {
      instructionsMount.addEventListener('input', (e) => {
        if (state.mode !== 'edit') return;
        const row = e.target.closest('[data-index]');
        if (!row || e.target.dataset.field !== 'step') return;
        state.draft.instructions[Number(row.dataset.index)] = e.target.value;
      });
      instructionsMount.addEventListener('click', (e) => {
        if (state.mode !== 'edit') return;
        if (e.target.id === 'add-instruction-btn') {
          state.draft.instructions.push('');
          instructionsMount.innerHTML = renderInstructionsHtml();
          return;
        }
        const removeBtn = e.target.closest('[data-remove-index]');
        if (removeBtn) {
          state.draft.instructions.splice(Number(removeBtn.dataset.removeIndex), 1);
          instructionsMount.innerHTML = renderInstructionsHtml();
        }
      });
    }

    if (notesMount) {
      notesMount.addEventListener('input', (e) => {
        if (state.mode === 'edit' && e.target.id === 'notes-textarea') {
          state.draft.notes = e.target.value;
        }
      });
    }
  }

  function render() {
    card.innerHTML = `
      ${renderImageHtml()}
      <div class="recipe-body">
        <div class="recipe-heading">
          <span class="badge badge-${recipe.meal_type}">${escapeHtml(recipe.meal_type)}</span>
          <h1>${escapeHtml(recipe.title)}</h1>
        </div>
        <p class="description">${escapeHtml(recipe.description)}</p>
        <p class="time-line">Prep ${recipe.prep_time_minutes} min &middot; Cook ${recipe.cook_time_minutes} min &middot; Total ${recipe.total_time_minutes} min</p>
        ${renderTagsHtml()}
        <div id="nutrition-mount">${renderNutritionHtml()}</div>
        <div class="servings-control">
          <label for="servings-input">Servings</label>
          <input type="number" id="servings-input" min="1" step="1" value="${state.servings}" ${state.mode === 'edit' ? 'disabled' : ''}>
        </div>
        <h2>Ingredients</h2>
        <div id="ingredients-mount">${renderIngredientsHtml()}</div>
        <h2>Instructions</h2>
        <div id="instructions-mount">${renderInstructionsHtml()}</div>
        ${saved ? `<h2>Notes</h2><div id="notes-mount">${renderNotesHtml()}</div>` : ''}
        <div class="actions" id="actions-mount">${renderActionsHtml()}</div>
        <p class="status-message" id="status-message"></p>
      </div>
    `;

    const servingsInput = card.querySelector('#servings-input');
    servingsInput.addEventListener('input', () => {
      const value = parseFloat(servingsInput.value);
      if (!value || value <= 0) return;
      state.servings = value;
      card.querySelector('#ingredients-mount').innerHTML = renderIngredientsHtml();
    });

    wireActions();
    wireEditDelegation();
  }

  render();
}
