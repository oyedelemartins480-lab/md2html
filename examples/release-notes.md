# How we cut page load from 9 seconds to 2

Most of our visitors are on mobile data. This is what we changed, in the order that mattered.

## Images came first

Photos were going out at full camera resolution. Resizing them to the size they are shown at removed most of the weight.

| Page | Before | After |
| --- | --- | --- |
| Home | 6.1 MB | 480 KB |
| Events | 11.4 MB | 720 KB |
| Contact | 1.2 MB | 95 KB |

## Then the database

The events page ran one query per event. One `JOIN` replaced all of them:

```python
events = (
    Event.objects
    .select_related("venue")        # one query, not fifty
    .filter(starts_at__gte=now())
    .order_by("starts_at")[:20]
)
```

> Measure before you change anything. Two of our "obvious" fixes did nothing.

## What we would do sooner

1. Test on a cheap phone, not a laptop
2. Set a page weight budget and fail the build when it is broken
3. Cache the pages that never change

*Figures in this example document are made up.*
