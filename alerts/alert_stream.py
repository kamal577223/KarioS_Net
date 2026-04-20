import time


def stream_alerts():
    while True:
        print("Monitoring threats...")
        time.sleep(2)


if __name__ == "__main__":
    stream_alerts()
