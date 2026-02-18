document.addEventListener('DOMContentLoaded', function() {
    const tripForm = document.getElementById('tripForm');

    if (tripForm) {
        tripForm.addEventListener('submit', async (e) => {
            e.preventDefault();

            const formData = new FormData(e.target);
            const data = {
                type: formData.get('type'),
                distance: formData.get('distance'),
                date: formData.get('date')
            };

            try {
                const response = await fetch('/add_trip', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(data)
                });
                if (response.ok) {
                    const result = await response.json();
                    const resultsDiv = document.getElementById('tripResults');
                    resultsDiv.innerHTML = `
                        <h3>Resultado del viaje:</h3>
                        <p>Tipo de vehículo: ${result.vehicle_type}</p>
                        <p>Emisiones de CO₂: ${result.emissions.toFixed(2)} kg</p>
                        <p>Recomendación: ${result.recommendation.message}</p>
                        ${result.recommendation.feasible ? '<p>¡Esta alternativa es factible!</p>' : '<p>Esta alternativa puede no ser factible para distancias largas.</p>'}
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
