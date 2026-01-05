import math
from expressions import Var, Num, Sin, Log, ensure_expr

# Section 13: Final deliverables - Driver program

if __name__ == "__main__":
    # 1. בניית הביטוי: (2x) + sin(4y) + (e^x)
    # שים לב שאנחנו משתמשים באופרטורים רגילים (+, *, **) בזכות ה-Magic Methods
    x = Var("x")
    y = Var("y")
    e = Var("e")

    # ביטוי: 2*x + sin(4*y) + e^x
    expr = (2 * x) + Sin(4 * y) + (e ** x)

    # 2. הדפסת הביטוי
    print(expr)

    # 3. הדפסת ערך הביטוי עם הצבה: x=2, y=0.25, e=2.71
    # sin(4 * 0.25) = sin(1) ≈ 0.84
    # 2 * 2 = 4
    # 2.71 ^ 2 ≈ 7.34
    # סה"כ ≈ 12.18
    env = {"x": 2, "y": 0.25, "e": 2.71}
    print(expr.evaluate(env))

    # 4. חישוב והדפסת הנגזרת לפי x
    # הנגזרת האנליטית צריכה להיות: 2 + 0 + e^x * ln(e) * 1
    # (הביטוי הגולמי יהיה ארוך ומורכב לפני פישוט)
    derivative = expr.differentiate("x")
    print(derivative)

    # 5. הערכת הנגזרת באותה נקודה
    # 2 + 7.34 * 1 = 9.34 בערך
    print(derivative.evaluate(env))

    # 6. פישוט הנגזרת והדפסה
    simplified_derivative = derivative.simplify()
    print(simplified_derivative)