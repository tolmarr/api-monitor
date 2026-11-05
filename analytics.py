from database import get_avg_response

averages = get_avg_response()

for url, average_ms in averages:
    print(f"{url}: {average_ms} ms")