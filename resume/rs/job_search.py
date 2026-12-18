import html
import json
import re
import urllib.error
import urllib.parse
import urllib.request

JOBICY_URL = 'https://jobicy.com/api/v2/remote-jobs'
MAX_JOBS_PER_SEARCH = 10


class JobSearchError(Exception):
    pass


def _clean_html(text):
    text = re.sub(r'<[^>]+>', ' ', text or '')
    text = html.unescape(text)
    return re.sub(r'\s+', ' ', text).strip()


def search_jobs(title):
    """Search Jobicy for remote jobs that match the title."""
    params = urllib.parse.urlencode({'count': MAX_JOBS_PER_SEARCH, 'tag': title})
    request = urllib.request.Request(
        f'{JOBICY_URL}?{params}',
        headers={'User-Agent': 'ResumeAnalyzer/1.0'},
    )

    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as exc:
        raise JobSearchError(f'Job search service returned status {exc.code}.') from exc
    except urllib.error.URLError as exc:
        raise JobSearchError('Cannot reach the job search service.') from exc
    except ValueError as exc:
        raise JobSearchError('Job search service returned an invalid response.') from exc

    jobs = []
    for item in (data.get('jobs') or [])[:MAX_JOBS_PER_SEARCH]:
        jobs.append({
            'title': item.get('jobTitle') or '',
            'company': item.get('companyName') or '',
            'location': item.get('jobGeo') or 'Remote',
            'url': item.get('url') or '',
            'source': 'jobicy',
            'description': _clean_html(item.get('jobDescription') or item.get('jobExcerpt')),
        })
    return jobs
