import json

def query_extension(exid, cfg, extcfg):
    with open(cfg, "r", encoding="utf-8") as cfg:
        config = json.load(cfg)
    if config != exid:
        new_status = True
    elif config == exid:
        new_status = False

    if new_status == True:
        print("Extension not found, continuing")
    elif new_status == False:
        print("Extensions pre-existing")
    
    

    

def ext_db(ar, id):
    if ar == "add":
        print(f"Adding entry for {id}")
    elif ar == "remove":
        print(f"Removing entry for {id}")
