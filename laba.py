
import time


OFF_STATE, HEATING, KEEP_WARM = "Выключен", "Нагрев", "Поддержание"
ON, OFF, REACHED = "включить", "выключить", "достигнута_температура"


TRANSITIONS = {
    (OFF_STATE, ON): HEATING,
    (OFF_STATE, OFF): OFF_STATE,
    (OFF_STATE, REACHED): OFF_STATE,
    (HEATING, ON): HEATING,
    (HEATING, OFF): OFF_STATE,
    (HEATING, REACHED): KEEP_WARM,
    (KEEP_WARM, ON): KEEP_WARM,
    (KEEP_WARM, OFF): OFF_STATE,
    (KEEP_WARM, REACHED): KEEP_WARM,
}


class MooreMachine:
    OUTPUTS = {
        OFF_STATE: "нагреватель выключен",
        HEATING: "нагрев на полной мощности",
        KEEP_WARM: "поддержание температуры",
    }

    def __init__(self):
        self.state = OFF_STATE

    def step(self, event):
        self.state = TRANSITIONS[(self.state, event)]

    def get_output(self):
        return self.OUTPUTS[self.state]



class MealyMachine:
    
    TABLE = {
        (OFF_STATE, ON): (HEATING, "включить нагреватель"),
        (OFF_STATE, OFF): (OFF_STATE, "нет действия"),
        (OFF_STATE, REACHED): (OFF_STATE, "нет действия"),
        (HEATING, ON): (HEATING, "нет действия"),
        (HEATING, OFF): (OFF_STATE, "выключить нагреватель"),
        (HEATING, REACHED): (KEEP_WARM, "перейти на поддержание"),
        (KEEP_WARM, ON): (KEEP_WARM, "нет действия"),
        (KEEP_WARM, OFF): (OFF_STATE, "выключить нагреватель"),
        (KEEP_WARM, REACHED): (KEEP_WARM, "нет действия"),
    }

    def __init__(self):
        self.state = OFF_STATE

    def process(self, event):
        self.state, action = self.TABLE[(self.state, event)]
        return action



def compare(repeats=10_000, attempts=7):
    events = [ON, REACHED, OFF, ON, OFF] * 2  

    def run_moore():
        moore = MooreMachine()
        t0 = time.perf_counter()
        for _ in range(repeats):
            for e in events:
                moore.step(e)
                moore.get_output()
        return time.perf_counter() - t0

    def run_mealy():
        mealy = MealyMachine()
        t0 = time.perf_counter()
        for _ in range(repeats):
            for e in events:
                mealy.process(e)
        return time.perf_counter() - t0

    
    t_moore = min(run_moore() for _ in range(attempts))
    t_mealy = min(run_mealy() for _ in range(attempts))

    print(f"Мур:  {t_moore:.4f} с")
    print(f"Мили: {t_mealy:.4f} с")
    print("Быстрее:", "Мили" if t_mealy < t_moore else "Мур")



class TuringMachine:
    def __init__(self, tape, rules, start="q0", final="qf", blank="_"):
        self.tape = dict(enumerate(tape))
        self.rules = rules
        self.state = start
        self.final = final
        self.blank = blank
        self.head = 0

    def run(self, verbose=False):
        while self.state != self.final:
            symbol = self.tape.get(self.head, self.blank)
            write, move, new_state = self.rules[(self.state, symbol)]
            if verbose:
                cells = range(min(self.tape), max(self.tape) + 2)
                tape = "".join(self.tape.get(i, self.blank) for i in cells)
                pointer = " " * (self.head - min(self.tape)) + "^"
                print(f"Состояние {self.state}, символ '{symbol}': пишем '{write}', "
                      f"двигаемся {move}, новое состояние {new_state}")
                print("  лента: " + tape)
                print("         " + pointer)
            self.tape[self.head] = write
            self.head += {"L": -1, "R": 1, "N": 0}[move]
            self.state = new_state
        cells = range(min(self.tape), max(self.tape) + 1)
        return "".join(self.tape.get(i, self.blank) for i in cells).strip(self.blank)


INCREMENT_RULES = {
    
    ("q0", "0"): ("0", "R", "q0"),
    ("q0", "1"): ("1", "R", "q0"),
    ("q0", "_"): ("_", "L", "q1"),
    
    ("q1", "1"): ("0", "L", "q1"),
    ("q1", "0"): ("1", "N", "qf"),
    ("q1", "_"): ("1", "N", "qf"),
}

if __name__ == "__main__":
    m, ml = MooreMachine(), MealyMachine()
    for e in [ON, REACHED, OFF]:
        m.step(e)
        print(f"Событие '{e}': Мур -> {m.get_output()}; Мили -> {ml.process(e)}")
    print()
    compare()
    print()
    print("Пошаговая работа машины Тьюринга для числа 101111:")
    print("Результат:", TuringMachine("101111", INCREMENT_RULES).run(verbose=True))
    print()
    
