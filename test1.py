from expressions import Num, Var, Add, Sub

if __name__ == "__main__":
    # הביטוי: x + 5
    expr = Add(Var("x"), Num(5))

    # גזירה לפי x
    # הציפייה: הנגזרת של x היא 1, הנגזרת של 5 היא 0. התוצאה: 1 + 0
    der = expr.differentiate("x")

    print(f"Expression: {expr}")  # (x + 5.0)
    print(f"Derivative: {der}")  # (1.0 + 0.0)
    print(f"Value: {der.evaluate({})}")  # 1.0