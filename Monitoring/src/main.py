from .config import load_conf
from .monitor import check_once
from .logging_setup import logg_format
import time

def main():
    

    conf = load_conf()
    time_int = conf.get("check_interval_seconds", str)
    while True:
        result = check_once(conf)
        logger = logg_format()
        apps = conf.get("app_name", [])


        head_ = result["s"].strftime("%Y-%m-%d %H:%M:%S")
        start_ = result["s"].strftime("%H:%M:%S")
        end_ = result["e"].strftime("%H:%M:%S")

        if result["tf"]:
            active_apps =", ".join(result["w"])
            apps_= f"Активные удалённые приложения: {active_apps} [ALERT]"
        else:
            apps_= f"Активные удалённые приложения: нет"


        log_text= (
            f"[{head_}]\n"
            f"Start time: {start_}\n"
            f"End time: {end_}\n"
            f"{apps_}\n"
            f"--------------------------------------\n"
        )
        print(log_text, end="")
        if result["tf"]:
            logger.info(log_text)
        else:
            logger.info(log_text)
            
        time.sleep(time_int)
     

if __name__ == "__main__":
    main()