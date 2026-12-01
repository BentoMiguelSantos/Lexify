import random
import re
import unicodedata

import numpy as np
import scipy.io.wavfile as wav
import sounddevice as sd
import speech_recognition as sr
from googletrans import Translator


# As palavras que o jogador verá, organizadas por dificuldade.
palavras = {
    "easy": ["oi", "pão", "bola", "banana"],
    "medium": ["maçã", "casa", "bolo", "flor"],
    "hard": ["sorvete", "como você está?", "bola", "banana"],
}

DURACAO = 3
TAXA_AMOSTRAGEM = 44100
ARQUIVO_AUDIO = "output.wav"
alternativas = {
    "oi": ["hello", "hey"],
    "pão": ["loaf of bread"],
    "bola": ["ball", "sphere"],
    "como você está?": ["how are you", "how are you doing"],
    "sorvete": ["ice cream", "icecream"],
}


def normalizar(texto):
    texto = unicodedata.normalize("NFKD", texto.casefold())
    texto = "".join(letra for letra in texto if not unicodedata.combining(letra))
    return " ".join(re.findall(r"[a-z0-9]+", texto))


def escolher_dificuldade():
    print("Escolha a dificuldade:")
    print("1 - Fácil (easy)")
    print("2 - Médio (medium)")
    print("3 - Difícil (hard)")

    opcoes = {"1": "easy", "2": "medium", "3": "hard"}
    while True:
        escolha = input("Digite 1, 2 ou 3 (ou 's' para sair): ").strip().lower()
        if escolha == "s":
            return None
        if escolha in opcoes:
            return opcoes[escolha]
        print("Opção inválida. Escolha 1, 2 ou 3.")


def traduzir(palavra, tradutor):
    """Pede a tradução ao Google Tradutor e devolve None se o serviço falhar."""
    try:
        return tradutor.translate(palavra, src="pt", dest="en").text
    except Exception as erro:
        print(f"Não consegui buscar a tradução agora: {erro}")
        return None


def gravar_e_reconhecer():
    """Grava pelo microfone, salva WAV e tenta reconhecer a resposta em inglês."""
    try:
        input(f"Pressione Enter e fale por {DURACAO} segundos...")
        print("🎙️ Gravando... fale agora!")
        gravacao = sd.rec(
            int(DURACAO * TAXA_AMOSTRAGEM),
            samplerate=TAXA_AMOSTRAGEM,
            channels=1,
            dtype="int16",
        )
        sd.wait()
        wav.write(ARQUIVO_AUDIO, TAXA_AMOSTRAGEM, np.asarray(gravacao, dtype=np.int16))
    except sd.PortAudioError as erro:
        print(f"Não consegui acessar o microfone: {erro}")
        print("Confira se o microfone está conectado e permitido no Windows.")
        return None

    reconhecedor = sr.Recognizer()
    try:
        with sr.AudioFile(ARQUIVO_AUDIO) as fonte:
            audio = reconhecedor.record(fonte)
        return reconhecedor.recognize_google(audio, language="en-US")
    except sr.UnknownValueError:
        print("Não consegui entender a fala. Tente falar com clareza.")
    except sr.RequestError as erro:
        print(f"O reconhecimento de fala não respondeu: {erro}")
        print("Confira sua conexão com a internet e tente novamente.")
    except OSError as erro:
        print(f"Não consegui salvar ou ler a gravação: {erro}")
    return None


def jogar():
    print("*" * 44)
    print("      JOGO DE PRONÚNCIA EM INGLÊS")
    print("*" * 44)
    print("Uma palavra em português vai aparecer. Diga a tradução em inglês.\n")

    dificuldade = escolher_dificuldade()
    if dificuldade is None:
        print("Até a próxima!")
        return

    lista = palavras[dificuldade]
    print(f"\nDificuldade escolhida: {dificuldade.upper()}")
    print(f"Serão {len(lista)} rodadas. Você pode digitar 's' entre elas para sair.\n")
    perguntas = random.sample(lista, k=len(lista))

    tradutor = Translator()
    pontos = 0
    jogadas = 0

    for numero, palavra in enumerate(perguntas, start=1):
        print(f"\n--- Rodada {numero}/{len(lista)} ---")
        print(f"Traduza e pronuncie: {palavra.upper()}")

        if input("Pressione Enter para continuar (ou 's' para sair): ").strip().lower() == "s":
            break

        resposta_correta = traduzir(palavra, tradutor)
        if resposta_correta is None:
            print("Esta rodada foi pulada porque não consegui obter a tradução.")
            continue

        reconhecida = gravar_e_reconhecer()
        jogadas += 1
        if reconhecida is None:
            print(f"Quase! A resposta esperada era: {resposta_correta}")
            continue

        print(f"Eu ouvi: {reconhecida}")
        respostas_validas = {normalizar(resposta_correta)}
        extras = next(
            (opcoes for chave, opcoes in alternativas.items()
             if normalizar(chave) == normalizar(palavra)),
            [],
        )
        respostas_validas.update(
            normalizar(opcao) for opcao in extras
        )

        if normalizar(reconhecida) in respostas_validas:
            pontos += 1
            print("✅ Correto! Muito bem!")
        else:
            print(f"❌ Quase! A tradução esperada era: {resposta_correta}")

    print("\n" + "=" * 44)
    print(f"Fim do jogo! Pontuação: {pontos}/{jogadas}")
    if jogadas == 0:
        print("Nenhuma rodada foi concluída desta vez.")
    elif pontos == jogadas:
        print("Excelente, você acertou todas!")
    elif pontos >= jogadas / 2:
        print("Bom trabalho! Continue praticando.")
    else:
        print("Continue praticando: cada tentativa ajuda a aprender.")
    print(f"A gravação mais recente fica em {ARQUIVO_AUDIO} na pasta do projeto.")
    print("O reconhecimento compara o texto ouvido; não mede cada som da pronúncia.")


if __name__ == "__main__":
    try:
        jogar()
    except KeyboardInterrupt:
        print("\nJogo encerrado. Deixe seu like!")

