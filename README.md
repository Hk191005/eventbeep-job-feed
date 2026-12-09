# EventBeep job feed (backend track)

A small Python API over the 325 fictional postings in the starter dataset.

```sh
python -m pip install pytest
python -m pytest -q
python -m jobfeed.api
```

Try `curl 'http://127.0.0.1:8000/jobs?city=Pune&q=analyst'`.

Both filters are optional. Cities match case-insensitively after alias normalization;
`q` matches part of the title, ignoring case. The endpoint returns a JSON array,
newest first, only including roles that accept 0 or 1 years of experience.
Unknown experience is excluded from the fresher feed. Duplicate jobs retain their
newest matching copy in search. The service uses only the Python standard library.
