def fact(n):
    return 1 if n <= 1 else n * fact(n - 1)

def outer():
    def inner():
        print("hi")
    helper()

def helper():
    pass

class Greeter:
    def hello(self):
        self.say("hi")