import csv
import psycopg

# connect
conn = psycopg.connect("host=db dbname=races user=lab password=change-me")
cur = conn.cursor()

# get everything
cur.execute("SELECT * FROM finishers ORDER BY race, seconds")
rows = cur.fetchall()

# write the file for the website
out = open("results.csv", "w")
w = csv.writer(out)
w.writerow(["race", "bib", "name", "contact", "time", "t2"])

for r in rows:
    try:
        # format the time
        s = r[4]
        h = s // 3600
        m = (s % 3600) // 60
        sec = s % 60
        t = str(h) + ":" + str(m) + ":" + str(sec)

        # minutes per km
        t2 = s / 10
        p = str(int(t2 // 60)) + ":" + str(int(t2 % 60))

        w.writerow([r[0], r[1], r[2], r[3], t, p])
    except:
        pass

out.close()
conn.close()

# TODO: ask Tom what t2 is for
# TODO: add the other races?
# runs every night at 2:00, after the timing job
print("done")
