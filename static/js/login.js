const form = document.getElementById('add-form');
const errorBox = document.getElementById('login-error');
const validate = new JustValidate('#add-form');
const submitButton = form.querySelector('button[type="submit"]');

validate
    .addField('#inputName', [{ rule: 'required', errorMessage: 'Введите логин' }])
    .addField('#inputPassword', [{ rule: 'required', errorMessage: 'Введите пароль' }])
    .onSuccess(async () => {
        submitButton.disabled = true;
        errorBox.hidden = true;

        try {
            const response = await fetch(form.action, {
                method: 'POST',
                body: new FormData(form),
            });
            const data = await response.json();

            if (response.ok) {
                window.location.replace(data.redirect);
                return;
            }
            errorBox.textContent = data.error;
            errorBox.hidden = false;
        } catch {
            errorBox.textContent = 'Не удалось войти. Обновите страницу и попробуйте снова';
            errorBox.hidden = false;
        } finally {
            submitButton.disabled = false;
        }
    });