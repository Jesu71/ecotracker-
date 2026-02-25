document.addEventListener('DOMContentLoaded', function() {
    const foodForm = document.getElementById('foodForm');

    if (foodForm) {
        foodForm.addEventListener('submit', async (e) => {
            e.preventDefault();

            const formData = new FormData(e.target);
            const data = {
                type: formData.get('type'),
                amount: formData.get('amount'),
                date: formData.get('date')
            };

            try {
                const response = await fetch('/add_food', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(data)
                });

                if (response.ok) {
                    const result = await response.json();
                    const resultsDiv = document.getElementById('foodResults');
                    resultsDiv.innerHTML = `
                        <h3>Resultado de la comida:</h3>
                        <p>Comida registrada: ${data.type}</p>
                        <p>Emisiones de CO₂: ${result.emissions.toFixed(2)} kg</p>
                        <p>Recomendación: ${result.message}</p>
                    `;
                    e.target.reset();
                } else {
                    const errorMessage = await response.text();
                    console.error('Error:', errorMessage);
                    alert(`Error: ${errorMessage}`);
                }
            } catch (error) {
                console.error('Error:', error);
                alert('Error al enviar la solicitud.');
            }
        });
    }
});