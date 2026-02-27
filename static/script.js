// Aguarda o carregamento completo da página
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM carregado!');
    
    // Adiciona evento de clique ao botão
    const botao = document.getElementById('btn-comecar');
    if (botao) {
        console.log('Botão encontrado!');
        botao.addEventListener('click', iniciarQuiz);
    } else {
        console.log('Botão NÃO encontrado!');
    }
});

// Quiz com perguntas genéricas e opções de múltipla escolha
const perguntas = [
    {
        texto: "Qual dessas atividades você mais gosta de fazer?",
        opcoes: ["Ajudar outras pessoas", "Explorar lugares novos", "Resolver problemas", "Criar coisas novas"]
    },
    {
        texto: "Como você prefere passar um fim de semana?",
        opcoes: ["Com a família", "Com os amigos", "Sozinho(a) relaxando", "Praticando esportes"]
    },
    {
        texto: "Qual desses lugares você gostaria de visitar?",
        opcoes: ["Praia", "Montanha", "Cidade grande", "Campo"]
    },
    {
        texto: "Que tipo de filme você mais gosta?",
        opcoes: ["Comédia", "Aventura", "Romance", "Fantasia"]
    },
    {
        texto: "Qual dessas comidas você prefere?",
        opcoes: ["Doce", "Salgado", "Frutas", "Massas"]
    },
    {
        texto: "O que te faz mais feliz?",
        opcoes: ["Ver outras pessoas felizes", "Conquistar algo novo", "Aprender algo diferente", "Relaxar sem fazer nada"]
    },
    {
        texto: "Qual dessas cores você mais gosta?",
        opcoes: ["Azul", "Vermelho", "Verde", "Amarelo"]
    },
    {
        texto: "Que tipo de animal você mais gosta?",
        opcoes: ["Cachorro", "Gato", "Pássaro", "Peixe"]
    },
    {
        texto: "Qual dessas qualidades você mais admira em alguém?",
        opcoes: ["Coragem", "Inteligência", "Bondade", "Humor"]
    },
    {
        texto: "O que você prefere fazer em uma viagem?",
        opcoes: ["Conhecer pontos turísticos", "Experimentar comidas locais", "Fazer amizades", "Descansar"]
    }
];

let respostas = [];
let perguntaAtual = 0;

// Função para iniciar o quiz
function iniciarQuiz() {
    console.log('Iniciando quiz...');
    
    // Esconde a tela inicial e mostra a tela do quiz
    const startScreen = document.getElementById('start-screen');
    const quizScreen = document.getElementById('quiz-screen');
    
    if (startScreen && quizScreen) {
        startScreen.classList.add('hidden');
        quizScreen.classList.remove('hidden');
        
        // Reseta as variáveis
        respostas = [];
        perguntaAtual = 0;
        
        // Mostra a primeira pergunta
        mostrarPergunta();
    } else {
        console.log('Erro: elementos não encontrados!');
    }
}

function mostrarPergunta() {
    if (perguntaAtual < perguntas.length) {
        const pergunta = perguntas[perguntaAtual];
        
        let opcoesHTML = '';
        pergunta.opcoes.forEach((opcao) => {
            // Escapa aspas simples na opção
            const opcaoEscapada = opcao.replace(/'/g, "\\'");
            opcoesHTML += `
                <div class="opcao-card" onclick="selecionarOpcao(this, '${opcaoEscapada}')">
                    ${opcao}
                </div>
            `;
        });
        
        const quizCard = document.getElementById('quiz-card');
        if (quizCard) {
            quizCard.innerHTML = `
                <h3 class="pergunta-texto">${pergunta.texto}</h3>
                <div class="opcoes-container">
                    ${opcoesHTML}
                </div>
                <div class="quiz-footer">
                    <p class="contador">Pergunta ${perguntaAtual + 1} de ${perguntas.length}</p>
                    <button onclick="proximaPergunta()" id="btn-proxima" disabled>PRÓXIMA</button>
                </div>
            `;
        }
    } else {
        enviarRespostas();
    }
}

// Função global para selecionar opção
window.selecionarOpcao = function(elemento, opcao) {
    console.log('Opção selecionada:', opcao);
    
    // Remove seleção anterior
    document.querySelectorAll('.opcao-card').forEach(card => {
        card.classList.remove('selecionado');
    });
    
    // Adiciona classe ao selecionado
    elemento.classList.add('selecionado');
    
    // Armazena a resposta
    respostas[perguntaAtual] = opcao;
    
    // Habilita o botão próximo
    const btnProxima = document.getElementById('btn-proxima');
    if (btnProxima) {
        btnProxima.disabled = false;
    }
}

// Função global para próxima pergunta
window.proximaPergunta = function() {
    console.log('Avançando para próxima pergunta');
    
    if (respostas[perguntaAtual]) {
        perguntaAtual++;
        mostrarPergunta();
    } else {
        alert('Por favor, selecione uma opção antes de continuar!');
    }
}

function enviarRespostas() {
    console.log('Enviando respostas:', respostas);
    
    const quizCard = document.getElementById('quiz-card');
    if (quizCard) {
        quizCard.innerHTML = `
            <div class="loading-container">
                <h3>Analisando suas respostas...</h3>
                <p>O Espelho Mágico está consultando os filmes Disney!</p>
                <div class="spinner"></div>
            </div>
        `;
    }
    
    fetch('/avaliar', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ respostas: respostas })
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Erro na resposta do servidor');
        }
        return response.json();
    })
    .then(data => {
        console.log('Resposta do servidor:', data);
        
        if (data.erro) {
            alert('Erro: ' + data.erro);
            reiniciar();
            return;
        }
        
        // Formata o ano
        let ano = data.data;
        if (ano && ano !== 'N/A' && ano.includes('-')) {
            ano = ano.split('-')[0];
        }
        
        const quizScreen = document.getElementById('quiz-screen');
        if (quizScreen) {
            quizScreen.innerHTML = `
                <div class="card resultado-card">
                    <h2>✨ Seu Filme Mágico ✨</h2>
                    
                    <div class="poster-container">
                        <img src="${data.poster}" 
                             alt="${data.nome}"
                             onerror="this.src='https://via.placeholder.com/500x750?text=Disney'">
                    </div>
                    
                    <h3>${data.nome}</h3>
                    <p><small>${ano}</small></p>
                    
                    <div class="guia-container">
                        <p><strong>🧚 Seu Guia Especial:</strong> ${data.guia}</p>
                    </div>
                    
                    <p class="sinopse">${data.sinopse}</p>
                    
                    <button onclick="reiniciar()" class="btn-recomecar">
                         RECOMEÇAR JORNADA 
                    </button>
                </div>
            `;
        }
    })
    .catch(error => {
        console.error('Erro detalhado:', error);
        alert('Ocorreu um erro ao conectar com o servidor. Tente novamente!');
        reiniciar();
    });
}

// Função global para reiniciar
window.reiniciar = function() {
    console.log('Reiniciando...');
    location.reload();
}

// Adiciona suporte para tecla Enter
document.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        const btnProxima = document.getElementById('btn-proxima');
        if (btnProxima && !btnProxima.disabled) {
            proximaPergunta();
        }
    }
});

console.log('Script carregado com sucesso!');