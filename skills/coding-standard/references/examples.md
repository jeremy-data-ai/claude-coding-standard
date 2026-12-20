# Before and after

Short examples per rule. The language does not matter; the pattern does.

## Rule 2: comments

```js
// Before
// Loop through the signs and add them to the list   (repeats the code)
// Changed after the bug where signs were upside down (history)
// const old = signs.map(rotate);                    (dead code)
for (const sign of signs) placed.push(place(sign));

// After
// Screen angles run clockwise, headings counter-clockwise from east.
const screenAngle = (heading) => (90 - heading + 360) % 360;
```

```python
# Before
def width(lane):
    # get the width
    return lane["w"] * 0.92  # 0.92 works better

# After
PAINT_SHARE = 0.92  # painted lines take 8% of a measured lane; design manual, table 4

def usable_width_m(lane):
    """Width a vehicle can use, in metres. Raises KeyError if the lane was not measured."""
    return lane["width_m"] * PAINT_SHARE
```

## Rule 3: hardcoded values

```python
# Before: a number that only fits the street it was tested on
if distance_m < 30 and area_m2 > 2:
    ...

# After: both limits come from what was measured
reach_m = street.cross_section.total_m          # as wide as this street
min_area_m2 = lanes.MIN_PART_M2                  # the same floor the lane measurement uses
if distance_m < reach_m and area_m2 > min_area_m2:
    ...
```

```js
// Before: environment and customer baked in
const api = "https://app.example.com/api";
if (customer === "Acme") limit = 500;

// After: configuration read once, checked, no silent default
const config = loadConfig(process.env);          // throws with the missing name
const limit = config.planLimits[customer.plan];  // a property of the plan, for every customer
```

```js
// Before: both sides assume a count nobody checks
const fields = parse(file);            // "always 20"
return fields[20];

// After
const fields = parse(file);
if (fields.length <= index) throw new RangeError(`field ${index} missing, got ${fields.length}`);
return fields[index];
```

## Rule 4: secrets

```python
# Before
client = Client(api_key="sk-live-...")                    # in the repository
url = f"{base}/mcp?token={token}"                         # in every access log

# After
client = Client(api_key=os.environ["BILLING_API_KEY"])    # KeyError at startup if missing
request = Request(f"{base}/mcp", headers={"Authorization": f"Bearer {token}"})
```

## Rule 5: authorisation on the server, per tenant

```js
// Before: trusts the id in the request
app.get("/plans/:id", async (req, res) => res.json(await db.plan(req.params.id)));

// After: the session decides whose data it is
app.get("/plans/:id", requireSession, async (req, res) => {
  const plan = await db.planForTenant(req.params.id, req.session.tenantId);
  if (!plan) return res.sendStatus(404);          // same answer for "not yours" and "not there"
  audit.record(req.session.userId, "plan.read", plan.id);
  res.json(plan);
});
```

## Rule 6: fail closed

```python
# Before
try:
    speed = fetch_speed(road)
except Exception:
    speed = 50                      # a guess that picks the wrong safety measure

# After
try:
    speed = fetch_speed(road, timeout_s=config.source_timeout_s)
except SourceError as err:
    raise PlanRefused(f"no speed limit for road {road.id}: {err}") from err
```

## Rule 7: replace, do not disable

```js
// Before
if (process.env.GENERATOR_OFF === "1") return gone(res);   // and 3,000 lines stay behind it
// After: the endpoint, its modules, its tests and the variable leave in one change.
```

## Rule 8: dependencies

```yaml
# Before
- uses: some-org/changed-files@v4          # a tag the owner can move
# After
- uses: some-org/changed-files@4e1f6a2c…   # the commit that was reviewed
```

```dockerfile
# Before
RUN pip install torch transformers          # a different build every time
# After
COPY requirements.lock .
RUN pip install --require-hashes -r requirements.lock
```

## Rule 9: gate on the real exit code

```sh
# Before: the exit code is that of tail, so a red run deploys
sh checks.sh | tail -1 && deploy

# After
sh checks.sh > checks.log 2>&1
status=$?
tail -1 checks.log
[ "$status" -eq 0 ] || exit "$status"
deploy
```

## Rule 11: an honest report

```text
Before: "Done, everything works."
After:  "Changed the export. Ran the 157 server tests: all pass. Did not run the browser
         tests for the drawing tools, so those are unverified."
```
