(() => {
    const form = document.getElementById('catalog-filters');
    const feedback = document.getElementById('catalog-feedback');
    const productsGrid = document.querySelector('.products');

    if (!form || !feedback || !productsGrid) {
        return;
    }

    // === Демонстрация асинхронности ===
    let currentController = null;  // для отмены устаревших запросов
    let searchTimer = null;        // для debounce поиска

    form.addEventListener('submit', (event) => {
        event.preventDefault();
        loadProducts(true);
    });

    // Debounce для поля поиска — не спамим API при каждом нажатии клавиши
    const searchInput = form.querySelector('[name="q"]');
    if (searchInput) {
        searchInput.addEventListener('input', () => {
            clearTimeout(searchTimer);
            searchTimer = setTimeout(() => loadProducts(true), 300);
        });
    }

    window.addEventListener('popstate', () => {
        restoreFiltersFromAddressBar();
        loadProducts();
    });

    async function loadProducts(updateAddress = false) {
        // Отменяем предыдущий запрос, если он ещё не завершился
        if (currentController) {
            currentController.abort();
        }
        currentController = new AbortController();

        // Визуальный индикатор загрузки
        feedback.textContent = 'Загрузка...';
        productsGrid.style.opacity = '0.5';
        productsGrid.style.pointerEvents = 'none';

        console.time('Загрузка товаров');

        try {
            const parameters = new URLSearchParams(new FormData(form));
            const response = await fetch(`${form.dataset.apiUrl}?${parameters}`, {
                headers: { Accept: 'application/json' },
                signal: currentController.signal,  // привязываем сигнал отмены
            });
            const result = await response.json();

            if (!response.ok) {
                feedback.textContent = JSON.stringify(result.errors);
                return;
            }

            feedback.textContent = '';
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

            if (updateAddress) {
                updateAddressBar(parameters);
            }
        } catch (error) {
            // Если запрос был отменён — это нормальная ситуация, не ошибка
            if (error.name === 'AbortError') {
                console.log('Предыдущий запрос отменён (race condition)');
                return;
            }
            feedback.textContent = error.message;
        } finally {
            // Восстанавливаем UI и очищаем контроллер
            productsGrid.style.opacity = '1';
            productsGrid.style.pointerEvents = 'auto';
            currentController = null;
            console.timeEnd('Загрузка товаров');
        }
    }

    function updateAddressBar(parameters) {
        const url = new URL(window.location.href);
        for (const name of ['q', 'category', 'slider', 'sort']) {
            url.searchParams.delete(name);
        }
        for (const [name, value] of parameters) {
            if (value) {
                url.searchParams.append(name, value);
            }
        }

        const nextAddress = `${url.pathname}${url.search}${url.hash}`;
        const currentAddress = `${window.location.pathname}${window.location.search}${window.location.hash}`;
        if (nextAddress !== currentAddress) {
            window.history.pushState({}, '', nextAddress);
        }
    }

    function restoreFiltersFromAddressBar() {
        const parameters = new URLSearchParams(window.location.search);
        form.querySelector('[name="q"]').value = parameters.get('q') || '';
        form.querySelector('[name="slider"]').value = parameters.get('slider') || '100000';
        form.querySelector('[name="sort"]').value = parameters.get('sort') || '';

        const selectedCategories = new Set(parameters.getAll('category'));
        for (const checkbox of form.querySelectorAll('[name="category"]')) {
            checkbox.checked = selectedCategories.has(checkbox.value);
        }

        showValue(form.querySelector('[name="slider"]').value);
    }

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