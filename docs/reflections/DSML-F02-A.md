# DSML-F02-A

**What I built.** A script that keeps each invoice line once, puts bad lines in their own file with a reason, and works out the net value of every clean line.

**One thing I was unsure about.** A line can have two problems, for example no date and a wrong quantity. I give only the first one, in the order date, quantity, item code, so each bad line is counted once and the counts add up.
