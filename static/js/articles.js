document.querySelectorAll("[data-delete-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
        const confirmed = window.confirm(
            "Удалить эту статью? Восстановить её после удаления не получится."
        );
        if (!confirmed) {
            event.preventDefault();
        }
    });
});
