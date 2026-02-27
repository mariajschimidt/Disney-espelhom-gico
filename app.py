import requests
import random
import google.generativeai as genai
from flask import Flask, render_template, request, jsonify
import re
import traceback
import os
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)

# CONFIGURAÇÕES DE API
TMDB_API_KEY = os.getenv("TMDB_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configuração Gemini
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

# Dicionário de filmes com imagens de fallback (URLs confiáveis)
FILMES_FALLBACK = {
    "Toy Story": {
        "poster": "https://m.media-amazon.com/images/M/MV5BMDU2ZWJlMjktMTRhMy00ZTA5LWEzNDgtYmNmZTEwZTViZWJkXkEyXkFqcGdeQXVyNDQ2OTk4MzI@._V1_FMjpg_UX1000_.jpg",
        "sinopse": "Um garoto chamado Andy adora brincar com seus brinquedos. Quando ele ganha um novo boneco chamado Buzz Lightyear, o velho xerife Woody passa a sentir ciúmes.",
        "ano": "1995",
        "personagem": "Woody"
    },
    "Frozen": {
        "poster": "https://m.media-amazon.com/images/M/MV5BMTQ1MjQwMTE5OF5BMl5BanBnXkFtZTgwNjk3MTcyMDE@._V1_FMjpg_UX1000_.jpg",
        "sinopse": "Acompanhada por um vendedor de gelo, a princesa Anna parte em uma jornada para encontrar sua irmã Elsa, cujos poderes congelaram o reino de Arendelle.",
        "ano": "2013",
        "personagem": "Elsa"
    },
    "Moana": {
        "poster": "https://m.media-amazon.com/images/M/MV5BMjI4MzU5NTExNF5BMl5BanBnXkFtZTgwNzY1MTEwMDI@._V1_FMjpg_UX1000_.jpg",
        "sinopse": "Uma jovem aventureira navega pelo Oceano Pacífico para salvar seu povo, acompanhada pelo semideus Maui.",
        "ano": "2016",
        "personagem": "Moana"
    },
    "O Rei Leão": {
        "poster": "https://m.media-amazon.com/images/M/MV5BYTYxNGMyZTYtMjE3MS00MzNjLWFjNmYtMDk3N2FmM2JiM2M1XkEyXkFqcGdeQXVyNjY5NDU4NzI@._V1_FMjpg_UX1000_.jpg",
        "sinopse": "O jovem leão Simba foge de seu reino após a morte de seu pai, mas precisa retornar para assumir seu lugar como rei.",
        "ano": "1994",
        "personagem": "Simba"
    },
    "Procurando Nemo": {
        "poster": "https://m.media-amazon.com/images/M/MV5BZjMxYzBiNjUtZDliNC00MTAyLTg1ODgtYmJhYjRkMjU3ZTVhXkEyXkFqcGdeQXVyMTUzMDUzNTI3._V1_FMjpg_UX1000_.jpg",
        "sinopse": "Um peixe-palhaço atravessa o oceano para encontrar seu filho capturado, fazendo amigos inesperados pelo caminho.",
        "ano": "2003",
        "personagem": "Dory"
    },
    "Divertida Mente": {
        "poster": "https://m.media-amazon.com/images/M/MV5BOTgxMDQwMDk0OF5BMl5BanBnXkFtZTgwNjU5OTI2NjE@._V1_FMjpg_UX1000_.jpg",
        "sinopse": "As emoções de uma menina precisam trabalhar juntas enquanto ela enfrenta mudanças em sua vida.",
        "ano": "2015",
        "personagem": "Alegria"
    },
    "Encanto": {
        "poster": "https://m.media-amazon.com/images/M/MV5BNjE5NzA4ZDctOTJkZi00NzM0LTkwOTYtMDI4MmNkMzIxODhkXkEyXkFqcGdeQXVyNjY1MTg4Mzc@._V1_FMjpg_UX1000_.jpg",
        "sinopse": "Uma família colombiana com poderes mágicos enfrenta desafios quando a magia começa a desaparecer.",
        "ano": "2021",
        "personagem": "Mirabel"
    },
    "Aladdin": {
        "poster": "https://m.media-amazon.com/images/M/MV5BZTg5ZTVmM2EtZjBmZC00MTc0LWI4MjktQGQ4NzM1MzcyYzljXkEyXkFqcGdeQXVyNTA4NzY1MzY@._V1_FMjpg_UX1000_.jpg",
        "sinopse": "Um jovem encontra uma lâmpada mágica e precisa usar seus desejos para conquistar o coração da princesa Jasmine.",
        "ano": "1992",
        "personagem": "Gênio"
    },
    "A Bela e a Fera": {
        "poster": "https://m.media-amazon.com/images/M/MV5BMTkyMDgwODY0OV5BMl5BanBnXkFtZTgwMjYzMzkzMTE@._V1_FMjpg_UX1000_.jpg",
        "sinopse": "Bela se oferece para ficar no lugar de seu pai como prisioneira de uma fera e acaba descobrindo o amor.",
        "ano": "1991",
        "personagem": "Bela"
    },
    "Up - Altas Aventuras": {
        "poster": "https://m.media-amazon.com/images/M/MV5BMTk3NDE2NzI4NF5BMl5BanBnXkFtZTgwNzE1MzEyMTE@._V1_FMjpg_UX1000_.jpg",
        "sinopse": "Um vendedor de balões idoso viaja para a América do Sul com sua casa flutuante, acompanhado por um jovem escoteiro.",
        "ano": "2009",
        "personagem": "Carl Fredricksen"
    }
}

def buscar_no_tmdb(nome_filme):
    """Busca poster e sinopse no TMDB"""
    url = f"https://api.themoviedb.org/3/search/movie?api_key={TMDB_API_KEY}&query={nome_filme}&language=pt-BR"
    try:
        res = requests.get(url, timeout=5)
        if res.status_code == 200:
            dados = res.json()
            if dados.get('results') and len(dados['results']) > 0:
                return dados['results'][0]
    except Exception as e:
        print(f"Erro ao buscar no TMDB: {e}")
    return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/avaliar', methods=['POST'])
def avaliar():
    try:
        dados = request.json
        respostas = dados.get('respostas', [])
        
        print(f"Respostas recebidas: {respostas}")
        
        # Prompt mais específico para o Gemini
        prompt = f"""
        Com base nestas respostas de um quiz de personalidade: {respostas}
        
        PERFIL DETECTADO:
        - Atividade favorita: {respostas[0] if len(respostas) > 0 else "não informado"}
        - Prefere passar tempo: {respostas[1] if len(respostas) > 1 else "não informado"}
        - Lugar preferido: {respostas[2] if len(respostas) > 2 else "não informado"}
        - Tipo de filme: {respostas[3] if len(respostas) > 3 else "não informado"}
        - Comida preferida: {respostas[4] if len(respostas) > 4 else "não informado"}
        - O que traz felicidade: {respostas[5] if len(respostas) > 5 else "não informado"}
        - Cor favorita: {respostas[6] if len(respostas) > 6 else "não informado"}
        - Animal favorito: {respostas[7] if len(respostas) > 7 else "não informado"}
        - Qualidade admirada: {respostas[8] if len(respostas) > 8 else "não informado"}
        - Estilo de viagem: {respostas[9] if len(respostas) > 9 else "não informado"}
        
        Com base neste perfil, recomende UM ÚNICO filme da Disney ou Pixar que combine com esta personalidade.
        
        IMPORTANTE: Varie suas recomendações! Não repita sempre o mesmo filme.
        Considere TODOS os filmes da Disney e Pixar, incluindo clássicos e modernos.
        
        Responda APENAS com o título do filme em português, sem aspas ou pontuação extra.
        Exemplos válidos: O Rei Leão, Frozen, Moana, Toy Story, Procurando Nemo, Up - Altas Aventuras, Divertida Mente, Encanto, Aladdin, A Bela e a Fera, etc.
        """
        
        response = model.generate_content(prompt)
        nome_sugerido = response.text.strip()
        
        print(f"Filme sugerido pelo Gemini: {nome_sugerido}")
        
        # Lista completa de filmes Disney/Pixar com seus personagens
        personagens_por_filme = {
            # Clássicos Disney
            "Branca de Neve e os Sete Anões": "Branca de Neve",
            "Pinóquio": "Pinóquio",
            "Fantasia": "Mickey Mouse",
            "Dumbo": "Dumbo",
            "Bambi": "Bambi",
            "Cinderela": "Cinderela",
            "Alice no País das Maravilhas": "Alice",
            "Peter Pan": "Sininho",
            "A Dama e o Vagabundo": "Lady",
            "A Bela Adormecida": "Aurora",
            "101 Dálmatas": "Cruella",
            "Mogli - O Menino Lobo": "Mogli",
            "Aristogatas": "Marie",
            "Robin Hood": "Robin Hood",
            "As Aventuras de Winnie the Pooh": "Ursinho Pooh",
            
            # Era de Ouro (Anos 90)
            "A Pequena Sereia": "Ariel",
            "A Bela e a Fera": "Bela",
            "Aladdin": "Gênio",
            "O Rei Leão": "Simba",
            "Pocahontas": "Pocahontas",
            "O Corcunda de Notre Dame": "Quasímodo",
            "Hércules": "Hércules",
            "Mulan": "Mushu",
            "Tarzan": "Tarzan",
            
            # Anos 2000
            "A Nova Onda do Imperador": "Kuzco",
            "Atlantis: O Reino Perdido": "Kida",
            "Lilo & Stitch": "Stitch",
            "Planeta do Tesouro": "Jim Hawkins",
            "Irmão Urso": "Kenai",
            "A Princesa e o Sapo": "Tiana",
            "Enrolados": "Rapunzel",
            "Tinker Bell": "Sininho",
            
            # Disney Moderno
            "Detona Ralph": "Ralph",
            "Frozen": "Elsa",
            "Operação Big Hero": "Baymax",
            "Zootopia": "Nick Wilde",
            "Moana": "Moana",
            "WiFi Ralph": "Vanellope",
            "Encanto": "Mirabel",
            
            # Pixar
            "Toy Story": "Woody",
            "Vida de Inseto": "Flik",
            "Toy Story 2": "Buzz Lightyear",
            "Monstros S.A.": "Mike Wazowski",
            "Procurando Nemo": "Dory",
            "Os Incríveis": "Sr. Incrível",
            "Carros": "Relâmpago McQueen",
            "Ratatouille": "Remy",
            "Wall-E": "Wall-E",
            "Up - Altas Aventuras": "Carl Fredricksen",
            "Toy Story 3": "Jessie",
            "Carros 2": "Mate",
            "Valente": "Merida",
            "Universidade Monstros": "Sullivan",
            "Divertida Mente": "Alegria",
            "O Bom Dinossauro": "Arlo",
            "Procurando Dory": "Dory",
            "Carros 3": "Cruz Ramirez",
            "Viva - A Vida é uma Festa": "Miguel",
            "Os Incríveis 2": "Mulher-Elástica",
            "Toy Story 4": "Forky",
            "Dois Irmãos": "Ian",
            "Soul": "Joe Gardner",
            "Luca": "Luca",
            "Red: Crescer é uma Fera": "Mei Lee",
            "Lightyear": "Buzz Lightyear",
            "Elementos": "Faísca"
        }
        
        # Função melhorada para encontrar personagem
        def encontrar_personagem(titulo_filme):
            if not titulo_filme:
                return None
                
            titulo_lower = titulo_filme.lower().strip()
            
            # Remove caracteres especiais para comparação
            titulo_simplificado = re.sub(r'[^\w\s]', '', titulo_lower)
            
            # Tenta correspondência exata
            for filme, personagem in personagens_por_filme.items():
                if filme.lower() == titulo_lower:
                    return personagem
            
            # Tenta correspondência parcial
            for filme, personagem in personagens_por_filme.items():
                filme_lower = filme.lower()
                filme_simplificado = re.sub(r'[^\w\s]', '', filme_lower)
                
                # Se o título do filme contém a chave ou vice-versa
                if (titulo_simplificado in filme_simplificado or 
                    filme_simplificado in titulo_simplificado):
                    return personagem
            
            # Tenta por palavras-chave
            for filme, personagem in personagens_por_filme.items():
                filme_lower = filme.lower()
                # Verifica se alguma palavra do título está no filme
                palavras_titulo = titulo_simplificado.split()
                for palavra in palavras_titulo:
                    if len(palavra) > 3 and palavra in filme_lower:
                        return personagem
            
            # Lista de personagens populares para fallback aleatório
            personagens_populares = [
                "Mickey Mouse", "Minnie Mouse", "Donald Duck", "Pateta",
                "Simba", "Elsa", "Moana", "Woody", "Buzz Lightyear",
                "Ariel", "Bela", "Aladdin", "Mulan", "Stitch"
            ]
            
            return random.choice(personagens_populares)
        
        # Tenta buscar no TMDB primeiro
        filme_tmdb = buscar_no_tmdb(nome_sugerido)
        
        # Se encontrou no TMDB, usa os dados da API
        if filme_tmdb:
            titulo_final = filme_tmdb.get('title', nome_sugerido)
            sinopse = filme_tmdb.get('overview', 'Uma história mágica espera por você!')
            ano = filme_tmdb.get('release_date', 'N/A')
            
            # URL do poster do TMDB
            poster_url = "https://via.placeholder.com/500x750?text=Disney+Movie"
            if filme_tmdb.get('poster_path'):
                poster_url = f"https://image.tmdb.org/t/p/w500{filme_tmdb['poster_path']}"
            
            # Encontra o personagem
            personagem_guia = encontrar_personagem(titulo_final)
            
        else:
            # Se não encontrou no TMDB, usa os dados de fallback
            filme_encontrado = None
            for filme in FILMES_FALLBACK.keys():
                if filme.lower() in nome_sugerido.lower() or nome_sugerido.lower() in filme.lower():
                    filme_encontrado = filme
                    break
            
            if filme_encontrado:
                dados_filme = FILMES_FALLBACK[filme_encontrado]
                titulo_final = filme_encontrado
                sinopse = dados_filme['sinopse']
                ano = dados_filme['ano']
                poster_url = dados_filme['poster']
                personagem_guia = dados_filme['personagem']
            else:
                # Fallback aleatório
                filme_aleatorio = random.choice(list(FILMES_FALLBACK.keys()))
                dados_filme = FILMES_FALLBACK[filme_aleatorio]
                titulo_final = filme_aleatorio
                sinopse = dados_filme['sinopse']
                ano = dados_filme['ano']
                poster_url = dados_filme['poster']
                personagem_guia = dados_filme['personagem']

        print(f"Título final: {titulo_final}")
        print(f"Personagem escolhido: {personagem_guia}")
        print(f"Poster URL: {poster_url}")

        return jsonify({
            "nome": titulo_final,
            "sinopse": sinopse,
            "poster": poster_url,
            "data": ano,
            "guia": personagem_guia
        })
        
    except Exception as e:
        print(f"Erro detalhado: {str(e)}")
        traceback.print_exc()
        
        # Retorno de emergência com filme aleatório do fallback
        filme_aleatorio = random.choice(list(FILMES_FALLBACK.keys()))
        dados_filme = FILMES_FALLBACK[filme_aleatorio]
        
        return jsonify({
            "nome": filme_aleatorio,
            "sinopse": dados_filme['sinopse'],
            "poster": dados_filme['poster'],
            "data": dados_filme['ano'],
            "guia": dados_filme['personagem']
        })

if __name__ == '__main__':
    app.run(debug=True)