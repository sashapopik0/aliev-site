const form = document.getElementById('post-form');
const statusBox = document.getElementById('post-status');
const submitButton = form.querySelector('button[type="submit"]');

function showStatus(text, type) {
    statusBox.textContent = text;
    statusBox.className = 'post-status post-status--' + type;
    statusBox.hidden = false;
}

form.addEventListener('submit', async (event) => {
    event.preventDefault();

    statusBox.hidden = true;
    submitButton.disabled = true;

    try {
        const response = await fetch(form.action, {
            method: 'POST',
            body: new FormData(form),  
        });

        const contentType = response.headers.get('content-type') || '';
        if (!contentType.includes('application/json')) {
            throw new Error('Сервер вернул не JSON');
        }

        const data = await response.json();
        const created = data.created || [];
        const errors = data.errors || [];

        const parts = [];
        if (created.length === 1) {
            parts.push('Статья выложена: «' + created[0] + '».');
        } else if (created.length > 1) {
            parts.push('Выложено статей: ' + created.length + '.');
        }
        parts.push(...errors);

        const type = created.length && !errors.length ? 'success' : 'error';
        showStatus(parts.join(' '), type);

        if (created.length) {
            form.reset();
        }
    } catch (error) {
        showStatus('Не удалось отправить. Обновите страницу и попробуйте снова.', 'error');
    } finally {
        submitButton.disabled = false;
    }
});