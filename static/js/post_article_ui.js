(() => {
    const form = document.getElementById('post-form');
    if (!form) return;

    const input = form.querySelector('input[type="file"]');
    const zone = form.querySelector('.dropzone');
    const title = zone.querySelector('.dropzone__title');
    const list = document.getElementById('file-list');
    const button = form.querySelector('button[type="submit"]');

    const MAX_SIZE = 10 * 1024 * 1024;
    const defaultTitle = title.textContent;

    function formatSize(bytes) {
        if (bytes < 1024 * 1024) {
            return Math.max(1, Math.round(bytes / 1024)) + ' КБ';
        }
        return (bytes / 1024 / 1024).toFixed(1).replace('.', ',') + ' МБ';
    }

    function render() {
        const files = Array.from(input.files);
        let allValid = files.length > 0;

        list.replaceChildren();
        list.hidden = files.length === 0;
        zone.classList.toggle('is-filled', files.length > 0);
        title.textContent = files.length
            ? 'Выбрано файлов: ' + files.length
            : defaultTitle;

        files.forEach((file) => {
            const item = document.createElement('li');
            const name = document.createElement('span');
            const size = document.createElement('span');

            name.className = 'file-list__name';
            name.textContent = file.name;
            size.className = 'file-list__size';

            if (!file.name.toLowerCase().endsWith('.docx')) {
                item.classList.add('is-invalid');
                size.textContent = 'нужен .docx';
                allValid = false;
            } else if (file.size > MAX_SIZE) {
                item.classList.add('is-invalid');
                size.textContent = 'больше 10 МБ';
                allValid = false;
            } else {
                size.textContent = formatSize(file.size);
            }

            item.append(name, size);
            list.append(item);
        });

        button.disabled = !allValid;
    }

    input.addEventListener('change', render);

    ['dragenter', 'dragover'].forEach((type) => {
        zone.addEventListener(type, () => zone.classList.add('is-dragover'));
    });
    ['dragleave', 'drop'].forEach((type) => {
        zone.addEventListener(type, () => zone.classList.remove('is-dragover'));
    });

    form.addEventListener('reset', () => setTimeout(render));

    render();
})();