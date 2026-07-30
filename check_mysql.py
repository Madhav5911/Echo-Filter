import pymysql

users = ['root', 'madhav', 'Madhav']
passwords = ['Madhav5911', 'madhav5911', 'Madhav@5911', 'madhav@5911', '5911', 'root', 'admin', '1234', '123456']

found = False
for u in users:
    for p in passwords:
        try:
            conn = pymysql.connect(host='127.0.0.1', user=u, password=p)
            print(f"SUCCESSFULLY CONNECTED! USER='{u}', PASSWORD='{p}'")
            conn.close()
            found = True
            break
        except Exception:
            pass
    if found:
        break

if not found:
    print("Could not connect with tested combinations.")
