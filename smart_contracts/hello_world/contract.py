from algopy import ARC4Contract, Box, String
from algopy.arc4 import abimethod

# Box key must be a compile-time constant for use in methods
GREETING_BOX_KEY = b"greeting"


class HelloWorld(ARC4Contract):
    @abimethod()
    def hello(self, name: String) -> String:
        message = "Hello, " + name
        greeting_box = Box(String, key=GREETING_BOX_KEY)
        greeting_box.value = message
        return message
