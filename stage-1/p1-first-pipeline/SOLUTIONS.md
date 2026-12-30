# The twelve problems of the week

Try to find at least four before you read this. Only two of the twelve raise an error.

| # | Day | What happens | Error? | Missing undercurrent | Post of the series |
|---|---|---|---|---|---|
| 1 | Monday | The app got 14 registrations, and the pipeline copied 12. Two people registered on Monday night in Chicago, when it was already Tuesday in UTC | No | Data management | 2.5 |
| 2 | Tuesday | The app deletes a registration, and the warehouse still has it | No | Data architecture | 2.3, 4.2 |
| 3 | Wednesday | The pipeline runs twice, and the day is there twice | No | Software engineering | 4.3 |
| 4 | Thursday | Four registrations go from pending to paid, and the warehouse still says pending | No | Data architecture | 4.2 |
| 5 | Thursday | A developer tries the payment form in production. Three registrations of "Test Test" count as sales | No | Data management | 8.2 |
| 6 | Friday | A free entry comes without an amount. The load stops halfway, with 8 of the 14 rows | Yes | Software engineering | 4.3 |
| 7 | Friday | The error only shows on the screen of whoever ran it | No | DataOps | 8.3 |
| 8 | Saturday | The app's team renames `amount` to `price` | Yes | Data management | 2.6, 4.5 |
| 9 | Sunday | Two paper forms from Thursday are typed in with their real date. Thursday was already copied | No | Data architecture | 2.5, 4.2 |
| 10 | Every day | The total adds pesos, dirhams, dollars, euros, rupees, and yen as if they were the same money | No | Data management | 10.2 |
| 11 | Every day | It runs because a person types a command | No | Orchestration | 8.1 |
| 12 | Every day | It only needs to read two tables, and it uses a user that can delete the database | No | Security | 11.1 |

`solution.py` copies the whole table in one transaction. That fixes 2, 3, 4, 6, and 9 at once, and it
also gives one total for each currency, which fixes 10. Number 1 only hides: this copy doesn't look at
days, so it comes back with the first report that counts by day.
