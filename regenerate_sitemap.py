#!/usr/bin/env python3
import os
import re
import glob
from datetime import datetime
from xml.etree.ElementTree import Element, SubElement, tostring
from xml.dom import minidom

REPO_PATH = os.path.dirname(os.path.abspath(__file__))
BASE_URL = 'https://adorisedigital.github.io/adorise-seo-day1'
CLUSTER_DIR_RE = re.compile(r'^cluster(\d+)$')


def find_html_files():
    files = []
    # Root HTML files
    for f in sorted(glob.glob(os.path.join(REPO_PATH, '*.html'))):
        files.append(f)

    # Dynamically discover all clusterN/ directories sorted numerically
    cluster_dirs = []
    for entry in os.listdir(REPO_PATH):
        full_path = os.path.join(REPO_PATH, entry)
        match = CLUSTER_DIR_RE.match(entry)
        if match and os.path.isdir(full_path):
            cluster_dirs.append((int(match.group(1)), entry, full_path))

    for _, _, cluster_path in sorted(cluster_dirs, key=lambda x: x[0]):
        for f in sorted(glob.glob(os.path.join(cluster_path, '*.html'))):
            files.append(f)

    return files, [name for _, name, _ in sorted(cluster_dirs, key=lambda x: x[0])]


urlset = Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
html_files, cluster_names = find_html_files()

print(f"Found {len(html_files)} HTML files across {len(cluster_names)} cluster directories")

for f in html_files:
    rel_path = os.path.relpath(f, REPO_PATH)
    if rel_path == 'index.html':
        url = BASE_URL + '/'
        priority = '1.0'
    else:
        url = BASE_URL + '/' + rel_path.replace('\\', '/')
        priority = '0.9'
    url_elem = SubElement(urlset, 'url')
    SubElement(url_elem, 'loc').text = url
    SubElement(url_elem, 'lastmod').text = datetime.now().strftime('%Y-%m-%d')
    SubElement(url_elem, 'changefreq').text = 'weekly'
    SubElement(url_elem, 'priority').text = priority

rough = tostring(urlset, 'utf-8')
reparsed = minidom.parseString(rough)
pretty = reparsed.toprettyxml(indent='  ')
lines = [line for line in pretty.split('\n') if line.strip()]
pretty = '\n'.join(lines) + '\n'

sitemap_path = os.path.join(REPO_PATH, 'sitemap.xml')
with open(sitemap_path, 'w', encoding='utf-8') as f:
    f.write(pretty)

print(f'Generated sitemap.xml with {len(html_files)} URLs')

# Verify all discovered clusters (and specifically the latest two) are present
with open(sitemap_path, 'r', encoding='utf-8') as f:
    content = f.read()
    missing = [c for c in cluster_names if f'/{c}/' not in content]
    if missing:
        print(f'ERROR: Missing clusters in sitemap: {missing}')
    else:
        print(f'SUCCESS: All {len(cluster_names)} clusters verified ({cluster_names[0]}..{cluster_names[-1]})')
    for cluster_name in cluster_names[-2:]:
        c_count = content.count(f'/{cluster_name}/')
        print(f'  {cluster_name}: {c_count} URLs')