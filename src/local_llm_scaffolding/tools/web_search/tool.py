# Copyright (c) 2026 Byte-Mechanic
# SPDX-License-Identifier: MIT

"""This tool searches and returns web results

This tool downloads the top 10 web page markdown files to the local conversatio
directory, to then read later.
"""

from ..utils import fetch_link_md
import logging
import requests
import json
import uuid
import pathlib


logger = logging.getLogger(__name__)
logger.info(f'Logger "{logger.name}" Initiated.')

local_workspace = pathlib.Path('/home/reggie/llm_workspace/')


# -> query & objective 
#     > compile list of sources
#     > Iterate through source_list
#         > Check relevancy of source with smaller model > Return T/F Tool Call
#         > With small model, and source converted to a string with line numbers, have the model generate an array of 2 element arrays, ech array element will contain the range of line numbers to keep for synthesis that would help serve the objective
#         > Add range chosen to a list of chosen_sources
#         > if chosen_sources is == to 10 or so, break
#     >  Switch to the default model, use the original context, ask the model to determine which sources are absoutely needed for the objective, only pass oone tool, that lets it select individual sources from the array.

def search(query) -> list[dict]:
    search_keep_keys = ['content', 'title', 'url', 'publishedDate', 'pubdate']
    try:
        raw_search = requests.post('http://localhost:8888/search',
                                       data={'q': query, 
                                             'format': 'json',
                                             'engines': 'google,duckduckgo'})
        raw_search.raise_for_status()
    except requests.HTTPError as e:
        error_text = (f'SearXNG instance could not be reached. '
                      f'Status code {raw_search.status_code}')
        logger.error(error_text)
        return error_text
    logger.info(f'raw_search_results:\n{json.dumps(raw_search.json(), indent=4)}')
    search_results = raw_search.json()['results']
    filtered_search_results = [{k:v 
                                for k,v in result.items() 
                                if k in search_keep_keys and v not in (None, '', [])} 
                               for result in search_results]
    logger.info(f'Returning filtered_search_results...\n'
                f'{json.dumps(filtered_search_results, indent=4)}')
    return filtered_search_results[:10]

def save_page(url: str) -> str:
    """
    Saves a given url to the model's workspace directory.
    """
    link_md = fetch_link_md(url)
    local_file = local_workspace.joinpath(f'web_search/{uuid.uuid4()}.md')
    if not (local_file.parent).exists():
        (local_workspace.joinpath('web_search/')).mkdir()
    with open(str(local_file), 'w') as page:
        page.write(link_md)
    return local_file

def run(llama_interface: LlamaInterface, query: str) -> list[dict]:
    """
    Takes a given query and saves the top 10 pages in the search to the local
    llm workspace directory.

    ARGS
    --------
        query:          Search query input from the LLM
    
    RETURNS
    --------
        list[dict]: A list of search results, each page's information, plus 
                    where the file was saved
    """
    logger.info("Executing web_search tool")
    results = search(query)
    for idx,result in enumerate(results):
        local_file = save_page(result['url'])
        results[idx]['local_file'] = str(local_file)
    return results

