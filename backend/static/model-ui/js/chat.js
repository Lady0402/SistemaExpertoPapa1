const chatWindow = document.getElementById('chat-window');
const chatInput = document.getElementById('chat-input');
const sendButton = document.getElementById('sendButton');

function getLastPrediction() {
  try {
    return JSON.parse(localStorage.getItem('agrodetect_last_prediction')) || null;
  } catch (e) {
    return null;
  }
}

function appendMessage(type, text) {
  const message = document.createElement('div');
  message.className = `message ${type}-message`;
  text.split('\n').forEach((line, index) => {
    const span = document.createElement('span');
    span.textContent = line;
    message.appendChild(span);
    if (index < text.split('\n').length - 1) {
      message.appendChild(document.createElement('br'));
    }
  });
  chatWindow.appendChild(message);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function sendChat() {
  const text = chatInput.value.trim();
  if (!text) return;

  appendMessage('user', text);
  chatInput.value = '';

  const lastPrediction = getLastPrediction();
  
  // Construir prompt con contexto del sistema experto
  let prompt = `Eres un asistente experto en plagas de papa. Responde de manera conversacional y útil sobre síntomas, identificación y control de plagas en cultivos de papa.

Contexto actual:`;
  
  if (lastPrediction) {
    prompt += `\nÚltima detección: ${lastPrediction.className} (confianza: ${(lastPrediction.probability * 100).toFixed(1)}%)`;
  }
  
  prompt += `

Conocimiento base sobre plagas de papa:
- Lancha (Phytophthora infestans): Manchas marrones/negras en hojas, moho blanco, pudrición de tubérculos. Control: fungicidas, rotación, semilla certificada.
- Babosa de la papa (Deroceras reticulatum): Agujeros irregulares, rastros de baba, daños nocturnos. Control: cebos específicos, barreras de cobre.
- Papa sana: Sin síntomas visibles, crecimiento normal.

Pregunta del usuario: ${text}

Responde de forma natural, como un experto agrícola conversacional. Si no sabes algo específico, sugiere consultar a un especialista.`;

  // Enviar a Ollama
  fetch('http://localhost:11435/api/generate', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      model: 'phi3:3.8b',
      prompt: prompt,
      stream: false
    })
  })
  .then(response => response.json())
  .then(data => {
    const response = data.response || 'Lo siento, no pude generar una respuesta. Verifica que Ollama esté ejecutándose.';
    appendMessage('bot', response);
  })
  .catch(error => {
    console.error('Error con Ollama:', error);
    // Fallback al sistema experto original
    const fallbackResponse = window.ExpertSystem.getResponse(text, { prediction: lastPrediction });
    appendMessage('bot', `Error de conexión con IA. Respuesta alternativa: ${fallbackResponse}`);
  });
}

sendButton.addEventListener('click', sendChat);
chatInput.addEventListener('keydown', (event) => {
  if (event.key === 'Enter') {
    event.preventDefault();
    sendChat();
  }
});

window.addEventListener('load', () => {
  const lastPrediction = getLastPrediction();
  if (lastPrediction) {
    appendMessage('bot', `🧾 Última detección guardada:\nPlaga: ${lastPrediction.className}\nConfianza: ${(lastPrediction.probability * 100).toFixed(1)}%\n\nHola, soy tu asistente agrícola con IA. Pregúntame sobre plagas de papa, síntomas o recomendaciones basadas en esta detección.`);
  } else {
    appendMessage('bot', 'Hola, soy tu asistente agrícola con IA. Pregúntame sobre plagas de papa, síntomas, control o cualquier duda sobre el cultivo. Puedo ayudarte de manera conversacional.');
  }
});
