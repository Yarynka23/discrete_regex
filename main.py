from __future__ import annotations
from abc import ABC, abstractmethod


class State(ABC):

    @abstractmethod
    def __init__(self) -> None:
        self.next_states=[]

    @abstractmethod
    def check_self(self, char: str) -> bool:
        """
        function checks whether occured character is handled by current ctate
        """
        pass

    def check_next(self, next_char: str) -> State | Exception:
        for state in self.next_states:
            if state.check_self(next_char):
                return state
        raise NotImplementedError("rejected string")


class StartState(State):

    def __init__(self):
        super().__init__()

    def check_self(self, char):
        return super().check_self(char)


class TerminationState(State):
    def __init__(self):
        super().__init__()
        self.next_states=[self]
    def check_self(self):
        return True


class DotState(State):
    """
    state for . character (any character accepted)
    """
    def __init__(self):
        super().__init__()
    def check_self(self, char: str):
        return char.isascii() and char.isalnum()

class AsciiState(State):
    """
    state for alphabet letters or numbers
    """
    # curr_sym = ""
    def __init__(self, symbol: str) -> None:
        super().__init__()
        self.symbol=symbol
    def check_self(self, curr_char: str) -> State | Exception:
        return curr_char==self.symbol

class StarState(State):
    def __init__(self, checking_state: State):
        super().__init__()
        self.checking_state=checking_state

    def check_self(self, char):
        return self.checking_state.check_self(char)

class PlusState(State):
    def __init__(self, checking_state: State):
        super().__init__()
        self.checking_state=checking_state

    def check_self(self, char):
        return self.checking_state.check_self(char)


class RegexFSM:
    def __init__(self, regex_expr: str) -> None:
        self.curr_state = StartState()
        prev_state = self.curr_state
        tmp_next_state = self.curr_state

        for char in regex_expr:
            new_state = self.__init_next_state(char, prev_state, tmp_next_state)

            if isinstance(new_state, (StarState, PlusState)):
                prev_state.next_states.pop()
                prev_state.next_states.append(new_state)
                tmp_next_state = new_state
            else:
                tmp_next_state.next_states.append(new_state)
                prev_state = tmp_next_state
                tmp_next_state = new_state
        tmp_next_state.next_states.append(TerminationState())

    def __init_next_state(
        self, next_token: str, prev_state: State, tmp_next_state: State
    ) -> State:
        new_state = None

        match next_token:
            case next_token if next_token == ".":
                new_state = DotState()
            case next_token if next_token == "*":
                new_state = StarState(tmp_next_state)
            case next_token if next_token == "+":
                new_state = PlusState(tmp_next_state)
            case next_token if next_token.isascii() and next_token.isalnum():
                new_state = AsciiState(next_token)
            case _:
                raise AttributeError(f"Character '{next_token}' is not supported")

        return new_state

    def check_string(self, target_string: str) -> bool:

        def match(current_state: State, index: int) -> bool:
            if isinstance(current_state, TerminationState):
                return index == len(target_string)
            if isinstance(current_state, StartState):
                return any(match(next_s, index) for next_s in current_state.next_states)
            if isinstance(current_state, (AsciiState, DotState)):
                if index < len(target_string) and current_state.check_self(target_string[index]):
                    return any(match(next_s, index + 1) for next_s in current_state.next_states)
                return False
            if isinstance(current_state, StarState):
                if index < len(target_string) and current_state.checking_state.check_self(target_string[index]):
                    if match(current_state, index + 1):
                        return True
                if any(match(next_s, index) for next_s in current_state.next_states):
                    return True
                return False
            if isinstance(current_state, PlusState):
                if index < len(target_string) and current_state.checking_state.check_self(target_string[index]):
                    if match(current_state, index + 1):
                        return True
                    if any(match(next_s, index + 1) for next_s in current_state.next_states):
                        return True
                return False

            return False
        return match(self.curr_state, 0)


if __name__ == "__main__":
    regex_pattern = "a*4.+hi"

    regex_compiled = RegexFSM(regex_pattern)

    print(regex_compiled.check_string("aaaaaa4uhi"))  # True
    print(regex_compiled.check_string("4uhi"))  # True
    print(regex_compiled.check_string("meow"))  # False
    regex_pattern = "a+4.+hi"
    regex_compiled = RegexFSM(regex_pattern)
    print(regex_compiled.check_string("aaaaaa4uhi"))  # True
    print(regex_compiled.check_string("4uhi"))  # False
    print(regex_compiled.check_string("meow"))  # False
