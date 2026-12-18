class BankingDFA:

    def __init__(self):

        self.states = {
            "q0", "q1", "q2", "q3",
            "q4", "q5", "q6", "q7"
        }

        self.alphabet = {
            "username_valid",
            "password_valid",
            "otp_generated",
            "otp_valid",
            "authentication_complete",
            "invalid",
            "lock"
        }

        self.initial_state = "q0"

        self.final_states = {"q5"}

        self.reject_states = {"q6", "q7"}

        self.transitions = {

            ("q0", "username_valid"): "q1",
            ("q0", "invalid"): "q6",

            ("q1", "password_valid"): "q2",
            ("q1", "invalid"): "q6",

            ("q2", "otp_generated"): "q3",
            ("q2", "invalid"): "q6",

            ("q3", "otp_valid"): "q4",
            ("q3", "invalid"): "q6",

            ("q4", "authentication_complete"): "q5",
            ("q4", "invalid"): "q6",

            ("q6", "lock"): "q7",

            ("q7", "lock"): "q7"
        }

    def transition(self, current_state, input_symbol):

        if current_state not in self.states:
            raise ValueError("Invalid DFA state")

        if input_symbol not in self.alphabet:
            raise ValueError("Invalid input symbol")

        return self.transitions.get(
            (current_state, input_symbol),
            "q6"
        )

    def process_input(self, input_sequence):

        current_state = self.initial_state

        history = [current_state]

        for symbol in input_sequence:

            current_state = self.transition(
                current_state,
                symbol
            )

            history.append(current_state)

        accepted = current_state in self.final_states

        return accepted, history

    def get_transition_table(self):

        table = []

        for (state, symbol), next_state in self.transitions.items():

            table.append({
                "Current State": state,
                "Input Symbol": symbol,
                "Next State": next_state
            })

        return table

    def get_dfa_details(self):

        return {
            "States": sorted(self.states),
            "Alphabet": sorted(self.alphabet),
            "Initial State": self.initial_state,
            "Final States": sorted(self.final_states),
            "Reject States": sorted(self.reject_states)
        }