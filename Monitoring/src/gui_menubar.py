import tkinter as tk
from datetime import datetime

from .logging_setup import logg_format
from .config import load_conf, get_app_names, corr_conf, add_app
from .monitor import check_once


def run_gui():


    conf = load_conf()
    logger = logg_format()
    interval = conf.get("check_interval_seconds", 300) 

    session_start = None
    last_apps_ = "нет"
    session_detected = set()
    running = False

    root = tk.Tk()
    root.title("Remote Monitor")
    root.geometry("2048x1024")
#net of the app
    root.grid_rowconfigure(0, weight=0)
    root.grid_rowconfigure(1, weight=1)
    root.grid_rowconfigure(2, weight=0)
    root.grid_columnconfigure(0, weight=1)
# for the uppper line there is button and flag
    t_frame = tk.Frame(root, bg="#484848", padx=10, pady=10)
    t_frame.grid(row=0, column=0, sticky="nsew")
    t_frame.grid_columnconfigure(0, weight=1)
    t_frame.grid_columnconfigure(1, weight=0)

    alert_g = tk.Label(
        t_frame,
        text = "Nothing",
        bg="#1fff00",
        font=("Arial", 25, "bold"),
        relief="groove",
    )
    alert_g.grid(row=0, column=0, sticky="nsew", padx=10)

    running=False

    def toggle():
        nonlocal running, session_start, last_apps_, session_detected

        running = not running

        if running:
            session_start = datetime.now()
            session_detected.clear()
            ss_btn.config(text="STOP")
            alert_g.config(text="Starting...", bg="#ffff99")
            run_check()
            return

        ss_btn.config(text="START")
        alert_g.config(text="Stopped", bg="#d3d3d3")

        if session_start is not None:
            session_end = datetime.now()

            head_ = session_end.strftime("%Y-%m-%d %H:%M:%S")
            start_s = session_start.strftime("%H:%M:%S")
            end_s = session_end.strftime("%H:%M:%S")

            if session_detected:
                apps_summary = ", ".join(session_detected)
            else:
                apps_summary = "нет"

            summary_text = (
                f"[{head_}]\n"
                f"Start time: {start_s}\n"
                f"End time:   {end_s}\n"
                f"Активные удалённые приложения: {apps_summary}\n"
                f"========== END OF SESSION ==========\n"
            )

            logger.info(summary_text)
            logs_text.insert("end", summary_text)
            logs_text.see("end")

        session_start = None
    ss_btn = tk.Button(
        t_frame,
        text="START",
        font=("Arial", 12),
        bg="#484848",
        command=toggle
    )
    ss_btn.grid(row=0, column=1, sticky="nsew",  padx=10, pady=(10, 0))

# for the middle panel there is log window and list of apps
    m_frame = tk.Frame(root, bg="#484848", padx=10, pady=10)
    m_frame.grid(row=1, column=0, sticky="nsew")
    m_frame.grid_columnconfigure(0, weight=1) #apps
    m_frame.grid_columnconfigure(1, weight=1) #logg
    m_frame.grid_rowconfigure(1, weight=1)
    m_frame.grid_rowconfigure(2, weight=0)

    logs = tk.Label(
        m_frame,
        text = "log",
        bg="#7A7A7A",
        font=("Arial", 25),
    )
    logs.grid(row=0, column=1, sticky="nsew", padx=10)

    logs_text = tk.Text(
        m_frame,
        bg="#7A7A7A",
        font=("Courier New", 10),
        wrap="word"
    )
    logs_text.grid(row=1, column=1, sticky="nsew", padx=10)

    aapps = tk.Label(
        m_frame,
        text = "List Of Apps",
        bg="#7A7A7A",
        font=("Arial", 25),
    )
    aapps.grid(row=0, column=0, sticky="nsew", padx=10)

    aapps_text = tk.Text(
        m_frame,
        bg="#7A7A7A",
        font=("Courier New", 10),
        wrap="word"
    )
    aapps_text.grid(row=1, column=0, sticky="nsew", padx=10)

    def refresh_apps_view():
        aapps_text.delete("1.0", "end")
        apps_list = "\n".join(get_app_names(conf))
        aapps_text.insert("end", apps_list + "\n")

    refresh_apps_view()
    new_app_entry = tk.Entry(
        m_frame,
        bg="#7A7A7A",
        font=("Arial", 12)
    )
    new_app_entry.grid(row=2, column=0, sticky="nsew", padx=10, pady=(10, 0))

    def add_app_():
        nonlocal conf
        name = new_app_entry.get().strip()
        if not name:
            return
        conf = add_app(conf, name)

        new_app_entry.delete(0, "end")

        refresh_apps_view()

    add_btn = tk.Button(
        m_frame,
        text="ADD",
        font=("Arial", 12),
        command=add_app_
    )
    add_btn.grid(row=3, column=0, sticky="e", padx=10, pady=(10, 0))

# for the lower line there is copy button  
    l_frame = tk.Frame(root, bg="#484848", padx=10, pady=10)
    l_frame.grid(row=2, column=0, sticky="nsew")
    l_frame.grid_rowconfigure(0, weight=1)
    l_frame.grid_columnconfigure(0, weight=1)
    l_frame.grid_columnconfigure(1, weight=0)
    copied = tk.Label(
        l_frame,
        text = "",
        font=("Arial", 25),
        bg = "#484848",
        fg="#ffffff"
        )
    copied.grid(row=0, column=0, sticky="w")

    copFlag = False

    def copy_log():
            text = logs_text.get("1.0", "end-1c")
            root.clipboard_clear()
            root.clipboard_append(text)
            copied.config(
                text = "Logs Copied!"
            )
            root.after(5000, lambda: copied.config(
                text=""
                ))
        
    copy_btn = tk.Button(
        l_frame,
        text="COPY",
        font=("Arial", 12),
        command=copy_log
    )
    copy_btn.grid(row=0, column=1, sticky="nsew", padx=10, pady=(10, 0))

    def run_check():
        nonlocal running, last_apps_, session_detected
        if not running:
            return

        result = check_once(conf)

        head_ = result["s"].strftime("%Y-%m-%d %H:%M:%S")
        start_ = result["s"].strftime("%H:%M:%S")
        end_ = result["e"].strftime("%H:%M:%S")


        if result["tf"]:
            active_list = result["w"]
            active_apps = ", ".join(active_list)
            apps_ = f"{active_apps} [ALERT]"


            session_detected.update(active_list)

            alert_g.config(
                text="[ALERT]",
                bg="#ff0000"
            )
        else:
            apps_ = "нет"

            alert_g.config(
                text="OK",
                bg="#1fff00"
            )

        last_apps_ = apps_

        log_text = (
            f"[{head_}]\n"
            f"Start time: {start_}\n"
            f"End time:   {end_}\n"
            f"Активные удалённые приложения: {apps_}\n"
            f"--------------------------------------\n"
        )

        if result["tf"]:
            logger.warning(log_text)
        else:
            logger.info(log_text)

        logs_text.insert("end", log_text)
        logs_text.see("end")

        root.after(interval * 1000, run_check)

    root.mainloop()


if __name__ == "__main__":
    run_gui()