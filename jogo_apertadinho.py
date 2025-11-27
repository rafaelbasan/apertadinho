import random
import streamlit as st

st.title("Jogo de Adivinhação :question:")

# Initialize session state variables if they don't exist
if 'num_jogadores' not in st.session_state:
    st.session_state.num_jogadores = 1
if 'range_min' not in st.session_state:
    st.session_state.range_min = 0
if 'range_max' not in st.session_state:
    st.session_state.range_max = 100
if 'secret_number' not in st.session_state:
    st.session_state.secret_number = None
if 'player_names' not in st.session_state:
    st.session_state.player_names = []
if 'scores' not in st.session_state:
    st.session_state.scores = []
if 'current_player_index' not in st.session_state:
    st.session_state.current_player_index = 0
if 'game_started' not in st.session_state:
    st.session_state.game_started = False
if 'guesses' not in st.session_state:
    st.session_state.guesses = {}
if 'game_over' not in st.session_state:
    st.session_state.game_over = False
if 'feedback_message' not in st.session_state:
    st.session_state.feedback_message = None
if 'winner_name' not in st.session_state:
    st.session_state.winner_name = None


# Input fields for number of players and range, disabled if game started
st.session_state.num_jogadores = st.number_input(
    "Quantidade de Jogadores",
    min_value=1,
    value=st.session_state.num_jogadores,
    step=1,
    disabled=st.session_state.game_started or st.session_state.game_over
)

st.session_state.range_min = st.number_input(
    "Número Mínimo do Intervalo",
    value=st.session_state.range_min,
    step=1,
    disabled=st.session_state.game_started or st.session_state.game_over
)

st.session_state.range_max = st.number_input(
    "Número Máximo do Intervalo",
    value=st.session_state.range_max,
    step=1,
    disabled=st.session_state.game_started or st.session_state.game_over
)


# Ensure range_min is less than range_max
if st.session_state.range_min >= st.session_state.range_max and not st.session_state.game_started and not st.session_state.game_over:
    st.error("O número mínimo deve ser menor que o número máximo. :x:")
else:
    if not st.session_state.game_started and not st.session_state.game_over:
        # Collect player names before the game starts
        st.subheader("Insira os nomes dos jogadores:")
        # Initialize player_names list with empty strings if the number of players changes
        if len(st.session_state.player_names) != st.session_state.num_jogadores:
             st.session_state.player_names = [''] * st.session_state.num_jogadores

        for i in range(st.session_state.num_jogadores):
            st.session_state.player_names[i] = st.text_input(
                f"Nome do Jogador {i+1}",
                value=st.session_state.player_names[i],
                key=f"player_name_{i}"
            )

        if st.button("Iniciar Jogo :video_game:"):
            if st.session_state.range_min < st.session_state.range_max:
                # Check if all player names are entered
                if all(name.strip() for name in st.session_state.player_names):
                    st.session_state.secret_number = random.randint(st.session_state.range_min, st.session_state.range_max)
                    # Initialize scores only if they don't exist or if the number of players changed
                    if not st.session_state.scores or len(st.session_state.scores) != st.session_state.num_jogadores:
                        st.session_state.scores = [0] * st.session_state.num_jogadores
                    st.session_state.current_player_index = 0
                    st.session_state.game_started = True
                    st.session_state.game_over = False
                    st.session_state.guesses = {name: [] for name in st.session_state.player_names}
                    st.rerun()
                else:
                    st.warning("Por favor, insira o nome de todos os jogadores. :warning:")
            else:
                st.error("Por favor, corrija o intervalo antes de iniciar o jogo. :x:")
    elif st.session_state.game_started:
        # Game is in progress - display game information and handle guesses
        st.subheader("Jogo em Andamento :arrow_forward:")
        st.write(f"Número secreto está entre {st.session_state.range_min} e {st.session_state.range_max}")
        st.write(f"É a vez de: **{st.session_state.player_names[st.session_state.current_player_index]}**")

        # Display feedback from the previous guess
        if st.session_state.feedback_message:
            feedback_type, message = st.session_state.feedback_message
            if feedback_type == "warning":
                st.warning(message)

        with st.form(key="guess_form"):
            guess = st.number_input(
                f"Digite seu palpite, {st.session_state.player_names[st.session_state.current_player_index]}:",
                min_value=st.session_state.range_min,
                max_value=st.session_state.range_max,
                key=f"current_guess_{st.session_state.current_player_index}"
            )
            submit_button = st.form_submit_button("Enviar Palpite :bulb:")

        if submit_button:
            player_index_who_guessed = st.session_state.current_player_index
            player_name_who_guessed = st.session_state.player_names[player_index_who_guessed]

            # Add the guess to the player's list of guesses
            st.session_state.guesses[player_name_who_guessed].append(guess)

            if guess == st.session_state.secret_number:
                st.session_state.scores[player_index_who_guessed] += 1
                st.session_state.game_started = False
                st.session_state.game_over = True
                st.session_state.feedback_message = None # Clear feedback on win
                st.session_state.winner_name = player_name_who_guessed
                st.success(f"🎉 Parabéns, {player_name_who_guessed}! Você acertou o número secreto! 🎉")
                st.balloons()
                st.rerun()
            elif guess < st.session_state.secret_number:
                st.session_state.feedback_message = ("warning", "Muito baixo. Tente um número maior. ⬇️")
            else:
                st.session_state.feedback_message = ("warning", "Muito alto. Tente um número menor. ⬆️")

            # Move to the next player if the guess was incorrect
            if guess != st.session_state.secret_number:
                st.session_state.current_player_index = (st.session_state.current_player_index + 1) % st.session_state.num_jogadores
            st.rerun() # Rerun to show feedback and switch to the next player
            
        st.subheader("Placar: 🏆")
        for i in range(st.session_state.num_jogadores):
            st.write(f"**{st.session_state.player_names[i]}**: {st.session_state.scores[i]} ponto(s)")

        st.subheader("Histórico de Palpites:")
        for player, guesses in st.session_state.guesses.items():
            st.write(f"**{player}**: {', '.join(map(str, guesses))}")

        if st.button("Encerrar Jogo :handshake:"):
            st.session_state.game_started = False
            st.session_state.game_over = True
            st.session_state.feedback_message = None
            st.session_state.winner_name = None # No winner if game is ended manually
            st.rerun()

    elif st.session_state.game_over:
        if st.session_state.winner_name:
            st.subheader(f"🏆 {st.session_state.winner_name} venceu a rodada! 🏆")
        else:
            st.subheader("Fim de Jogo :chequered_flag:")

        st.write(f"O número secreto era: **{st.session_state.secret_number}**")
        st.subheader("Placar Final: 🏆")
        for i in range(st.session_state.num_jogadores):
            st.write(f"**{st.session_state.player_names[i]}**: {st.session_state.scores[i]} ponto(s)")

        if st.button("Jogar Novamente :repeat:"):
            # Reset game state for a new game
            st.session_state.secret_number = None
            st.session_state.current_player_index = 0
            st.session_state.game_started = False
            st.session_state.game_over = False
            st.session_state.guesses = {}
            st.session_state.feedback_message = None
            st.session_state.winner_name = None
            st.rerun()
