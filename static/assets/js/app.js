document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('[data-confirm]').forEach((form) => {
    form.addEventListener('submit', (event) => {
      const message = form.getAttribute('data-confirm') || 'Continue with this action?';
      if (!window.confirm(message)) event.preventDefault();
    });
  });

  const imageInput = document.querySelector('[data-image-preview-input]');
  const imagePreview = document.querySelector('[data-image-preview]');
  if (imageInput && imagePreview) {
    imageInput.addEventListener('change', () => {
      const file = imageInput.files && imageInput.files[0];
      if (!file) return;
      if (!file.type.startsWith('image/')) return;
      imagePreview.src = URL.createObjectURL(file);
      imagePreview.classList.remove('d-none');
    });
  }
});
