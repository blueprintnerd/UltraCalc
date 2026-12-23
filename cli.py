import sys
import functools
import argparse
import operator 

parser = argparse.ArgumentParser(description="Process a file and print details.")
buffer = ""
stop_bit = 0

parser.add_argument("--calcapi", action="apiparse", help="Programatic API for UltraCalc")

#TODO: hand most of these things over to extensionparser

def apiparse():
    #TODO: Implement the API stuff
    print("Not implemented yet")

def extension_help():
        print("Extension commands \n ext install <file.uce> - Install a uce extension \n ext list - List installed extensions")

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
        #TODO: Add something to account for division by zero 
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
        if num1 == 0:
            return
        if num2 == 0:
            return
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
    if statcode == 33:
        print("Invalid Extension")
    else: 
        print("Ultracalc 0.5.0 Run help for commands. \n")
        buffer = input("uc> ")
        if parse_buffer(buffer) == 32:
            print("Syntax invalid")
        else:
            pass;