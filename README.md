# 🏆 Research Week Programming Contest

A browser-based programming contest platform built for **Research Week** at **Shahid Rajaee Teacher Training University (Tehran)**, together with the university's **Scientific Programming Association**.

Participants register, solve programming problems in **Python** or **C++**, and see their code judged instantly. Scores are stored in a database, so the **live ranking is shared across every participant's device**.

🔗 **Live demo:** https://srttu-programming-week.vercel.app

---

## ✨ Features

- **60 programming problems**, from easy to challenging, each worth its own number of points
- **In-browser code execution** for **Python** and **C++**; no compiler or judge server needed
- **Automatic judging** against multiple test cases, showing the input, expected output and your output when a test fails
- **Trial runs** with custom input that don't count toward your score
- **Code editor** with syntax highlighting
- **Participant registration** (first name, last name, student ID, phone number, optional field of study)
- **Personal countdown timer** per participant; the organizer sets the contest duration, and submissions close when time runs out
- **Live ranking**, split by day, ordered by points, then problems solved, then time of the last solve
- **PDF export** of the ranking
- **Exit & submit** button so the next participant can use the same computer
- Persian (RTL) interface with the Vazirmatn font
- Deployed on **Vercel**, with results stored in a **database**

---

## 🧭 How a contest runs

1. **Set the duration:** before the contest, the organizer opens the "Ready?" card and uses **⚙ Set time (organizer)** to enter the contest length in minutes.
2. **Register:** each participant enters their details.
3. **Start:** pressing **▶ Start** begins the participant's personal timer.
4. **Solve:** write code in Python or C++, press **Run & submit**, and earn the problem's points when every test passes.
5. **Finish:** **Exit & submit** frees the computer for the next participant.
6. **Results:** open the **Ranking** tab to follow the standings or export a PDF.

---

## 🧮 Scoring rules

- Each problem has its own point value, awarded **only when all test cases pass**.
- Points for a problem are counted **once**; resubmitting a solved problem adds nothing.
- Ranking order: **more points** → **more problems solved** → **earlier time of the last solve**.

---

## 🛠 Tech stack

| Part | Tool |
| --- | --- |
| Frontend | Plain HTML, CSS and JavaScript |
| Python execution | [Skulpt](https://skulpt.org/) (runs in the browser) |
| C++ execution | [JSCPP](https://github.com/felixhao28/JSCPP) (runs in the browser) |
| Fonts | Vazirmatn, Lalezar |
| Hosting | [Vercel](https://vercel.com/) |
| Data | Database for participants and scores |

Each library and font is used under its own license.

---

## ⚠️ Limitations

- Code is run by **interpreters, not real compilers**. Core language features work, but parts of the C++ standard library (such as `vector` and `algorithm`) may be unsupported. The problems are designed to be solvable with the basics.
- Read input with `input()` in Python and `cin` in C++.
- Because judging happens in the participant's browser, this platform is meant for **supervised, in-person contests**, not high-stakes online exams.

---

## 💻 Running locally

```bash
git clone https://github.com/<username>/<repo>.git
cd <repo>
```

<!-- TODO: add the exact install / dev commands and the database environment variables used by the project. -->

---

## 🤝 Contributing

Issues and pull requests are welcome.

---

## 👩‍💻 Credits

Designed and developed by **Narges Eidani**, with the **Scientific Programming Association of Shahid Rajaee Teacher Training University, Tehran**.

---

## 📄 License

Choose a license (for example MIT) and add a `LICENSE` file to the repository.
