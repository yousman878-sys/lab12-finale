// Main JavaScript
document.addEventListener('DOMContentLoaded', function() {
    // Alert auto-dismiss
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transition = 'opacity 0.3s';
            setTimeout(() => {
                alert.remove();
            }, 300);
        }, 5000);
    });

    // Form validation
    const forms = document.querySelectorAll('.property-form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const requiredSelect = this.querySelector('select[required]');
            if (requiredSelect && !requiredSelect.value) {
                e.preventDefault();
                alert('Veuillez remplir tous les champs obligatoires');
            }
        });
    });

    // Auto slider for property images (cards + detail pages)
    const sliders = document.querySelectorAll('.auto-slider');
    sliders.forEach(slider => {
        const slides = slider.querySelectorAll('.cover-slide, .detail-slide');
        if (slides.length <= 1) return;

        let current = 0;
        const interval = Number(slider.dataset.interval || 3000);

        setInterval(() => {
            slides[current].classList.remove('active');
            current = (current + 1) % slides.length;
            slides[current].classList.add('active');
        }, interval);
    });

    // Highlight active filter button based on current page URL
    const filterNav = document.querySelector('.filters');
    if (filterNav) {
        const currentUrl = window.location.pathname + window.location.search;
        const buttons = filterNav.querySelectorAll('.btn-filter');
        
        buttons.forEach(btn => {
            btn.classList.remove('active');
            
            const btnUrl = btn.getAttribute('href');
            const btnText = btn.innerText.trim();
            
            // Check if this button matches current page
            if (btnUrl === currentUrl) {
                btn.classList.add('active');
            } else if (btnText === 'Tous') {
                // Highlight 'Tous' on root pages or index pages
                if (currentUrl === '/' || currentUrl === '/admin' || currentUrl === '/admin/' || currentUrl === '/') {
                    btn.classList.add('active');
                }
            } else {
                // Check if button text matches URL parameter
                if (currentUrl.includes(encodeURIComponent(btnText))) {
                    btn.classList.add('active');
                }
            }
        });
    }
});

// Format currency
function formatCurrency(value) {
    return new Intl.NumberFormat('fr-DZ', {
        style: 'currency',
        currency: 'DZD'
    }).format(value);
}

// Export data as XML
function exportAsXML(data, filename) {
    const element = document.createElement('a');
    element.setAttribute('href', 'data:application/xml;charset=utf-8,' + encodeURIComponent(data));
    element.setAttribute('download', filename);
    element.style.display = 'none';
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
}

// Image upload preview
function previewImages(input) {
    const preview = document.getElementById('image-preview');
    if (input.files) {
        preview.innerHTML = '';
        Array.from(input.files).forEach(file => {
            if (file.type.startsWith('image/')) {
                const reader = new FileReader();
                reader.onload = function(e) {
                    const img = document.createElement('img');
                    img.src = e.target.result;
                    img.className = 'preview-image';
                    img.style.width = '100px';
                    img.style.height = '100px';
                    img.style.objectFit = 'cover';
                    img.style.margin = '5px';
                    img.style.borderRadius = '4px';
                    preview.appendChild(img);
                };
                reader.readAsDataURL(file);
            }
        });
    }
}

// Delete image confirmation
function deleteImage(propId, filename) {
    if (confirm('Êtes-vous sûr de vouloir supprimer cette image ?')) {
        fetch(`/delete_image/${propId}/${filename}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                location.reload();
            } else {
                alert('Erreur lors de la suppression: ' + data.message);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert('Erreur lors de la suppression');
        });
    }
}
