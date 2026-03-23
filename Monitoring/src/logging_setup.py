import logging
from .config import root

def path_log():
    return root / "monitoring.log"

def logg_format():
    logg= logging.getLogger("remote_monitor")
    logg.setLevel(logging.INFO )

    if logg.handlers:
        return logg
    
    logg.setLevel(logging.INFO )

    llg= path_log()
    
    handler = logging.FileHandler(llg, encoding= "utf-8") 

    fmt = logging.Formatter("%(message)s")
    handler.setFormatter (fmt)

    logg.addHandler(handler)
    logg.propagate = False

    return logg
