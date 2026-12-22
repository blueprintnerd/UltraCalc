import sys
import functools
import operator 

buffer = ""
stop_bit = 0

def parse_buffer(buffer):
    if "add" in buffer:
        numbers = buffer.replace(",", " " ).split()
        if "add" in numbers:
            numbers.remove("add")
        total = sum(int(n) for n in numbers)
        print(total)
    elif "sub" in buffer:
        print("sub")
        parts = buffer.replace(",", " ").split()
        
        numbers = [float(x) for x in parts if x != "sub"]
        
        if numbers:
            result = functools.reduce(operator.sub, numbers)
            print(result)

        #TODO: floatize then int
    elif "mul" in buffer:
        print("mul")
        numbers = buffer.replace(",", " ").split()
        numbers.remove("mul")
        num1 = numbers[0]
        num2 = numbers[1]

        num1 = int(num1)
        num2 = int(num2)
        product = num1 * num2
        print(product)


        return;
    elif "div" in buffer:
        print("div")
        numbers = buffer.replace(",", " ").split()
        numbers.remove("div")
        num1 = numbers[0]
        num2 = numbers[1]
        num1 = int(num1)
        num2 = int(num2)
        product = num1 / num2
        print(product)              
        return;
    elif "mod" in buffer:
        print("mod")
        numbers = buffer.replace(",", " ").split()
        numbers.remove("mod")
        num1 = numbers[0]
        num2 = numbers[1]
        num1 = int(num1)
        num2 = int(num2)
        product = num1 % num2
        print(product)       
    elif "ext" in buffer:
        forparse = buffer.split()
        print("ext")
        cmds = buffer.replace(",", " ").split()
        if "start" in cmds:
            print("start not implemented")
    else:
        err_msg = 32
        return err_msg

while stop_bit == 0:
    print("Ultracalc 0.5.0 Run help for commands. \n")
    buffer = input("uc> ")
    if parse_buffer(buffer) == 32:
        print("Syntax invalid")
    else:
        pass;