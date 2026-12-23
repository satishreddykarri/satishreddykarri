<img src="assets/lineup.svg" width="100%" alt="Who killed the server? A police lineup of four suspects: DNS, the Database, the Cache and the Friday Deploy. 2:47 AM. The API stops answering. One of these four did it.">

Your case. Question the suspects, then make your accusation.

## Question the suspects

<details>
<summary><img src="assets/dns.svg" width="56" align="middle" alt=""> &nbsp;<b>DNS</b></summary>
<br>

> "It's always me, isn't it? Not tonight. I answered every single call."

```text
02:47:03  dns    lookup api.internal   ok   4 ms
```

</details>

<details>
<summary><img src="assets/database.svg" width="56" align="middle" alt=""> &nbsp;<b>The Database</b></summary>
<br>

> "They all came at once. Every request, straight to me. I had nothing left."

```text
02:31:04  db     connections    41 / 100
02:31:09  db     connections   100 / 100
02:47:00  db     too many clients, refusing connections
```

</details>

<details>
<summary><img src="assets/cache.svg" width="56" align="middle" alt=""> &nbsp;<b>The Cache</b></summary>
<br>

> "I usually take most of the traffic. Then I looked down and I was empty. Everything I knew, gone in the same second."

```text
02:31:00  cache  expired 48,210 keys in 1 s
02:31:01  cache  hit rate   96%  ->  0%
```

</details>

<details>
<summary><img src="assets/deploy.svg" width="56" align="middle" alt=""> &nbsp;<b>The Friday Deploy</b></summary>
<br>

> "Me? I was in and out by 6:31 PM. Tests were green. I only changed one line."

```diff
18:31:00  deploy  warm the cache, then go home
- ttl := 6*time.Hour + rand.N(4*time.Hour)
+ ttl := 8 * time.Hour
```

</details>

## Make your accusation

<details>
<summary><b>It was DNS</b></summary>
<br>

Not this time. It answered in 4 ms while everything else was falling over. Check the logs again.

</details>

<details>
<summary><b>It was the Database</b></summary>
<br>

That's where it hurt, not where it started. A hundred connections in five seconds means something stopped protecting it. **What stood in front of the database?**

</details>

<details>
<summary><b>It was the Cache</b></summary>
<br>

Very close. It did lose everything at 2:31 AM. But a cache only forgets when it's told to. **What happened exactly eight hours earlier?**

</details>

<details>
<summary><b>It was the Friday Deploy</b></summary>
<br>

<img src="assets/case-closed.svg" width="100%" alt="Case closed. It went out at 6:31 PM and changed one line. Eight hours later, at 2:31 AM, everything expired at once.">

You got it. The old code gave each key a slightly different expiry time. The new line gave them all the same one, so the whole cache emptied in one second and every request landed on the database. It's called a **cache stampede**, and putting the randomness back fixes it.

The database crashed, but the cause was one line, eight hours earlier. Finding that line is my favourite part of the job. **If you solved it, we should talk:** [satishreddykarri121@gmail.com](mailto:satishreddykarri121@gmail.com)

</details>

## The detective

I'm **Karri Sai Krishna Naga Satish Reddy**, a backend developer at Digno Solutions. When something breaks, I trace it back to where it started. I'm also doing my M.Tech, and I run [TechTraze](https://www.instagram.com/techtraze/), where I show how everyday tech really works.

| My kit | |
|:--|:--|
| **Every case** | Go, Gin, PostgreSQL, SQL, REST APIs, Docker, Git, GitHub Actions, Postman |
| **When it needs AI** | Python, YOLOv8, OpenCV, Scikit-learn, Pandas, LangGraph, n8n |
| **When it needs a face** | JavaScript, React, Node.js, Express.js, Flutter |
| **Other places data hides** | MongoDB, Firebase, Supabase, Splunk, Tableau |

## Call the detective

[Email](mailto:satishreddykarri121@gmail.com) · [LinkedIn](https://www.linkedin.com/in/karri-sai-krishna-naga-satish-reddy-5ab5b1264/) · [Portfolio](https://satishreddykarri.github.io/Portfolio/) · [LeetCode, 400+ solved](https://leetcode.com/u/nagasatishreddykarri/) · [Kaggle](https://kaggle.com/karrinagasatishreddy) · [Instagram](https://instagram.com/satishreddykarri_121)
