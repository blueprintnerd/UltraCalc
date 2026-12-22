import sys
import functools
import operator 

buffer = ""
stop_bit = 0

def parse_buffer(buffer):
    if "add" in buffer:
        numbers = buffer.replace(",", " ").split()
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
        numbers = buffer.split()
        return;
    elif "div" in buffer:
        print("div")
        numbers = buffer.split()
        return;
    elif "mod" in buffer:
        print("mod")
        numbers = buffer.split()
        return;
    elif "ext" in buffer:
        forparse = buffer.split()
        print("ext")
        return;
    else:
        err_msg = 32
        return err_msg

while stop_bit == 0:
    print("Ultracalc 0.1. Run help for commands. \n")
    buffer = input("uc> ")
    if parse_buffer(buffer) == 32:
        sys.exit()
    else: 
        print("This is a valid thing.")