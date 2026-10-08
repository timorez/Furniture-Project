(() => {
    const form = document.getElementById('catalog-filters');
    const feedback = document.getElementById('catalog-feedback');
    const productsGrid = document.querySelector('.products');

    if (!form || !feedback || !productsGrid) {
        return;
    }

    form.addEventListener('submit', async (event) => {
        event.preventDefault();
        feedback.textContent = '';

        try {
            const parameters = new URLSearchParams(new FormData(form));
            const response = await fetch(`${form.dataset.apiUrl}?${parameters}`, {
                headers: { Accept: 'application/json' },
            });
            const result = await response.json();

            if (!response.ok) {
                feedback.textContent = JSON.stringify(result.errors);
                return;
            }

            productsGrid.replaceChildren();
            for (const product of result.products) {
                productsGrid.append(createProductCard(product));
            }

            if (result.count === 0) {
                const emptyState = document.createElement('p');
                emptyState.textContent = document.documentElement.lang === 'en'
                    ? 'No products match these filters.'
                    : 'По заданным фильтрам товары не найдены.';
                productsGrid.append(emptyState);
            }
        } catch (error) {
            feedback.textContent = error.message;
        }
    });

    function createProductCard(product) {
        const link = document.createElement('a');
        link.href = product.url;
        link.className = 'product-link';

        const card = document.createElement('div');
        card.className = 'product-card';

        const imageContainer = document.createElement('div');
        imageContainer.className = 'product-image';
        if (product.image_url) {
            const image = document.createElement('img');
            image.src = product.image_url;
            image.alt = product.title;
            imageContainer.append(image);
        } else {
            imageContainer.textContent = document.documentElement.lang === 'en'
                ? 'No photo'
                : 'Нет фото';
        }

        const title = document.createElement('div');
        title.className = 'product-title';
        title.textContent = product.title;

        const description = document.createElement('div');
        description.className = 'product-desc';
        description.textContent = product.shortdesc;

        const footer = document.createElement('div');
        footer.className = 'product-footer';
        const price = document.createElement('span');
        price.className = 'product-price';
        price.textContent = `${product.price} ₽`;

        footer.append(price);
        card.append(imageContainer, title, description, footer);
        link.append(card);
        return link;
    }
})();
