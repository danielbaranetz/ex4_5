from abc import ABC, abstractmethod
import math


class Expression(ABC):

    # --- Magic Methods (Section 11 & 12) ---

    def __add__(self, other):
        return Add(self, ensure_expr(other))

    def __radd__(self, other):
        return Add(ensure_expr(other), self)

    def __sub__(self, other):
        return Sub(self, ensure_expr(other))

    def __rsub__(self, other):
        return Sub(ensure_expr(other), self)

    def __mul__(self, other):
        return Mul(self, ensure_expr(other))

    def __rmul__(self, other):
        return Mul(ensure_expr(other), self)

    def __truediv__(self, other):
        return Div(self, ensure_expr(other))

    def __rtruediv__(self, other):
        return Div(ensure_expr(other), self)

    def __pow__(self, other):
        return Pow(self, ensure_expr(other))

    def __rpow__(self, other):
        return Pow(ensure_expr(other), self)

    def __neg__(self):
        return Neg(self)

    @abstractmethod
    def simplify(self):
        pass

    @abstractmethod
    def differentiate(self, var):
        pass

    @abstractmethod
    def evaluate(self, env):
        pass

    @abstractmethod
    def variables(self):
        pass

    @abstractmethod
    def assign(self, var, expr):
        pass

    @abstractmethod
    def __str__(self):
        pass


class UnaryOp(Expression):

    def __init__(self, operand):
        self.operand = operand

    def variables(self):
        return self.operand.variables()  # תיקון שגיאת כתיב: variables

    def assign(self, var, expr):
        new_operand = self.operand.assign(var, expr)
        return type(self)(new_operand)  # תיקון: type(self)


class BinaryOp(Expression):
    def __init__(self, left, right):
        self.left = left
        self.right = right

    def variables(self):
        return self.left.variables() | self.right.variables()

    def assign(self, var, expr):
        new_left = self.left.assign(var, expr)
        new_right = self.right.assign(var, expr)
        return type(self)(new_left, new_right)


class Num(Expression):

    def simplify(self):
        return self
    def __init__(self, value):
        self.value = float(value)

    def differentiate(self, var):
        return Num(0.0)

    def evaluate(self, env=None):
        return self.value

    def variables(self):
        return set()

    def assign(self, var, expr):
        return self

    def __str__(self):
        return str(self.value)


class Var(Expression):

    def simplify(self):
        return self
    def __init__(self, name):
        self.name = name

    def differentiate(self, var):
        if self.name == var:
            return Num(1.0)
        else:
            return Num(0.0)

    def evaluate(self, env):
        if env is not None and self.name in env:
            return env[self.name]
        else:
            raise NameError(f"Variable '{self.name}' is not defined in the environment.")

    def variables(self):  # <--- תיקון: שינינו את השם מ-assign ל-variables
        return {self.name}

    def assign(self, var, expr):
        if self.name == var:
            return expr
        return self

    def __str__(self):
        return self.name


class Add(BinaryOp):
    "Represents the addition of two expressions"

    def simplify(self):
        left = self.left.simplify()
        right = self.right.simplify()

        if isinstance(left, Num) and isinstance(right, Num):
            return Num(left.value + right.value)

        # 2. חוק האפס: x + 0 = x
        if isinstance(right, Num) and right.value == 0:
            return left
        if isinstance(left, Num) and left.value == 0:
            return right

        return Add(left, right)
    def differentiate(self, var):
        return Add(self.left.differentiate(var), self.right.differentiate(var))

    def evaluate(self, env):
        return self.left.evaluate(env) + self.right.evaluate(env)

    def __str__(self):
        return f"({self.left} + {self.right})"


class Sub(BinaryOp):

    def simplify(self):
        left = self.left.simplify()
        right = self.right.simplify()

        if isinstance(left, Num) and isinstance(right, Num):
            return Num(left.value - right.value)

        # X - 0 = X
        if isinstance(right, Num) and right.value == 0:
            return left

        if str(left) == str(right):
            return Num(0)

        return Sub(left, right)

    def differentiate(self, var):
        return Sub(self.left.differentiate(var), self.right.differentiate(var))

    def evaluate(self, env):
        return self.left.evaluate(env) - self.right.evaluate(env)

    def __str__(self):
        return f"({self.left} - {self.right})"


class Mul(BinaryOp):

    def simplify(self):
        left = self.left.simplify()
        right = self.right.simplify()

        if isinstance(left, Num) and isinstance(right, Num):
            return Num(left.value * right.value)

        # X * 0 = 0 (מספיק שאחד מהם הוא 0)
        if (isinstance(left, Num) and left.value == 0) or \
                (isinstance(right, Num) and right.value == 0):
            return Num(0)

        # X * 1 = X
        if isinstance(left, Num) and left.value == 1:
            return right
        if isinstance(right, Num) and right.value == 1:
            return left

        return Mul(left, right)

    def differentiate(self, var):
        return Add(
            Mul(self.left.differentiate(var), self.right),
            Mul(self.left, self.right.differentiate(var))
        )

    def evaluate(self, env):
        return self.left.evaluate(env) * self.right.evaluate(env)

    def __str__(self):
        return f"({self.left} * {self.right})"


class Neg(UnaryOp):

    def simplify(self):
        simple_op = self.operand.simplify()
        if isinstance(simple_op, Num):
            return Num(-simple_op.value)
        return Neg(simple_op)

    def differentiate(self, var):
        return Neg(self.operand.differentiate(var))

    def evaluate(self, env):
        return -self.operand.evaluate(env)

    def __str__(self):
        return f"(-{self.operand})"


class Sin(UnaryOp):

    def simplify(self):
        simple_op = self.operand.simplify()
        if isinstance(simple_op, Num):
            return Num(math.sin(simple_op.value))
        return Sin(simple_op)

    def differentiate(self, var):
        return Mul(Cos(self.operand), self.operand.differentiate(var))

    def evaluate(self, env):
        return math.sin(self.operand.evaluate(env))

    def __str__(self):
        return f"sin({self.operand})"


class Cos(UnaryOp):

    def simplify(self):
        simple_op = self.operand.simplify()
        if isinstance(simple_op, Num):
            return Num(math.cos(simple_op.value))
        return Cos(simple_op)

    def differentiate(self, var):
        return Mul(Neg(Sin(self.operand)), self.operand.differentiate(var))

    def evaluate(self, env):
        return math.cos(self.operand.evaluate(env))

    def __str__(self):
        return f"cos({self.operand})"


class Div(BinaryOp):

    def simplify(self):
        left = self.left.simplify()
        right = self.right.simplify()

        if isinstance(left, Num) and isinstance(right, Num):
            if right.value == 0:
                raise ZeroDivisionError("Division by zero in simplify")
            return Num(left.value / right.value)

        # 0 / X = 0
        if isinstance(left, Num) and left.value == 0:
            return Num(0)

        # X / 1 = X
        if isinstance(right, Num) and right.value == 1:
            return left

        # X / X = 1
        if str(left) == str(right):
            return Num(1)

        return Div(left, right)

    def differentiate(self, var):
        numerator = Sub(
            Mul(self.left.differentiate(var), self.right),
            Mul(self.left, self.right.differentiate(var))
        )
        denominator = Pow(self.right, Num(2))
        return Div(numerator, denominator)

    def evaluate(self, env):
        return self.left.evaluate(env) / self.right.evaluate(env)

    def __str__(self):
        return f"({self.left} / {self.right})"


class Pow(BinaryOp):

    def simplify(self):
        base = self.left.simplify()
        exponent = self.right.simplify()

        if isinstance(base, Num) and isinstance(exponent, Num):
            return Num(base.value ** exponent.value)

        # X ^ 0 = 1
        if isinstance(exponent, Num) and exponent.value == 0:
            return Num(1)

        # X ^ 1 = X
        if isinstance(exponent, Num) and exponent.value == 1:
            return base

        # 0 ^ X = 0 (בהנחה ש-X לא 0)
        if isinstance(base, Num) and base.value == 0:
            return Num(0)

        return Pow(base, exponent)

    def differentiate(self, var):
        # הנוסחה: exponent * base^(exponent - 1) * base_derivative
        base = self.left
        exponent = self.right
        return Mul(
            Mul(exponent, Pow(base, Sub(exponent, Num(1)))),
            base.differentiate(var)
        )

    def evaluate(self, env):
        return self.left.evaluate(env) ** self.right.evaluate(env)

    def __str__(self):
        return f"({self.left}^{self.right})"


class Log(BinaryOp):

    def simplify(self):
        base = self.left.simplify()
        expr = self.right.simplify()

        if isinstance(base, Num) and isinstance(expr, Num):
            return Num(math.log(expr.value, base.value))

        # log(x, x) = 1
        if str(base) == str(expr):
            return Num(1)

        return Log(base, expr)

    def differentiate(self, var):
        base = self.left
        expr = self.right
        return Div(
            expr.differentiate(var),
            Mul(expr, Log(Var("e"), base))
        )

    def evaluate(self, env):
        # math.log(x, base)
        base_val = self.left.evaluate(env)
        expr_val = self.right.evaluate(env)
        return math.log(expr_val, base_val)

    def __str__(self):
        return f"log({self.left}, {self.right})"


def ensure_expr(value):
    """
    Helper function to ensure that the value is an Expression.
    If it's a number (int/float), wrap it in a Num object.
    """
    if isinstance(value, Expression):
        return value
    return Num(value)