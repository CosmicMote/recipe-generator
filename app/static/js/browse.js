const BASE_PATH = window.BASE_PATH || '';

document.querySelectorAll('.delete-btn').forEach((btn) => {
  btn.addEventListener('click', async () => {
    if (!window.confirm('Delete this saved recipe?')) return;
    const id = btn.dataset.recipeId;
    const response = await fetch(`${BASE_PATH}/api/recipes/${id}`, { method: 'DELETE' });
    if (response.ok || response.status === 404) {
      btn.closest('.recipe-card-thumb').remove();
    } else {
      window.alert('Could not delete recipe. Please try again.');
    }
  });
});
