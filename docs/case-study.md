# Case study: how and why I built ReliantOps

## The story

I had been interested in cloud for a long time, but I didn't know which direction to choose. After
leaving my last job, I looked at real cloud roles and found that cloud operations overlapped with
some of the work I had already done. I built ReliantOps to learn it by doing: run an application,
watch it, break it and bring it back.

The hardest part wasn't a tool. It was choosing a direction and sticking with it.

I used AI tools for help along the way, and ran and checked each step myself.

## Tools, and why I chose them

Two limits shaped most choices: a laptop with 8 GB of memory, and a budget of zero.

| Tool | Why I used it | Why not the alternative |
|---|---|---|
| FastAPI | Checks requests and creates API documentation automatically | Flask needs extra parts for this; Django includes more than a small API needs |
| PostgreSQL | A real relational database from the start | SQLite would have meant switching databases later |
| Docker Compose | One command starts the whole system | Running Kubernetes every day is heavy on this laptop |
| Prometheus and Grafana | Free, and they run locally next to the app | CloudWatch is built mainly for AWS, and the app does not run there |
| GitHub Actions | Runs beside the code, with no server to look after | Jenkins needs its own server |
| Terraform | The network is written down and can be reviewed | Clicking in the AWS console is harder to review and repeat |
| kind | Runs a small Kubernetes cluster inside Docker | A cloud cluster costs money |
| Helm | One package with one settings file | Plain manifests need editing for every change |
| Ansible | Finds changed settings and repairs only those | In a shell script I would have to write those checks myself |
| A rule-based incident script | Free, and gives the same answer every time | An AI model could cost money and suggest causes that are not in the data |

The first two choices are recorded in more detail in the [decision records](decisions/).

## What broke, and what fixed it

| What broke | What I did | What I learned |
|---|---|---|
| Prometheus failed to start four times after restarts | Mounted the whole configuration folder instead of single files. No repeat in the three restarts recorded afterwards, but the cause was not proven | Say "fixed so far" until there is proof |
| Ports 8000 and 9090 stopped answering, although the containers were running | Recreated the two containers and wrote the steps down | "Running" does not mean "reachable" |
| The first CI run on my pull request failed | A settings file existed only on my laptop. CI now creates a dummy one | My laptop can hide missing pieces |
| Rebuilding the same code changed 7 packages | Pinned the packages and images to exact versions | The same code is not always the same build |
| Drive C: was down to about 9 GB free | Backed up the database, copied Docker's disk, compared checksums, then moved it | Make sure you can go back before a risky change |
| My incident script blamed the database when only the API was down | Found it in a planned drill, corrected it and added a test | A tool is not reliable until it has been tried in a real failure |
| The README left out how to create the settings files and database tables | Added the steps and followed them in a clean copy | Follow your own instructions as a stranger would |

## What I chose not to do

- **Deploy to AWS.** I designed it and wrote the network code, but running it could cost money.
- **Claim more than I tested.** Results are recorded with their limits, including tests that did not
  give a clear answer.

## What I would do next

1. Add Alertmanager, so that someone is told when an alert fires.
2. Test recovery from a real application crash, not only a planned stop.
3. Monitor the Kubernetes cluster as well as the Compose stack.
4. Make a small, short-lived cloud deployment with a clear cost limit.

## See the proof

- [Evidence and limits](metrics-and-evidence.md)
- [Failure tests](reliability-testing.md)
- [Troubleshooting guide](troubleshooting.md)
