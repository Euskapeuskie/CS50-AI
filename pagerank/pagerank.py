import os
import random
import re
import sys

DAMPING = 0.85
SAMPLES = 10000


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python pagerank.py corpus")
    corpus = crawl(sys.argv[1])
    ranks = sample_pagerank(corpus, DAMPING, SAMPLES)
    print(f"PageRank Results from Sampling (n = {SAMPLES})")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")
    ranks = iterate_pagerank(corpus, DAMPING)
    print(f"PageRank Results from Iteration")
    for page in sorted(ranks):
        print(f"  {page}: {ranks[page]:.4f}")


def crawl(directory):
    """
    Parse a directory of HTML pages and check for links to other pages.
    Return a dictionary where each key is a page, and values are
    a list of all other pages in the corpus that are linked to by the page.
    """
    pages = dict()

    # Extract all links from HTML files
    for filename in os.listdir(directory):
        if not filename.endswith(".html"):
            continue
        with open(os.path.join(directory, filename)) as f:
            contents = f.read()
            links = re.findall(r"<a\s+(?:[^>]*?)href=\"([^\"]*)\"", contents)
            pages[filename] = set(links) - {filename}

    # Only include links to other pages in the corpus
    for filename in pages:
        pages[filename] = set(link for link in pages[filename] if link in pages)

    return pages


def transition_model(corpus: dict, page, damping_factor):
    """
    Return a probability distribution over which page to visit next,
    given a current page.

    With probability `damping_factor`, choose a link at random
    linked to by `page`. With probability `1 - damping_factor`, choose
    a link at random chosen from all pages in the corpus.
    """

    ans = {}

    for p in corpus:
        # The page links to anything at all
        if len(corpus[page]) > 0:
            ans[p] = (1.0 - damping_factor) / len(corpus)
            if p in corpus[page]:
                ans[p] += damping_factor / len(corpus[page])
        # The page links to no other page --> even disttribution
        else:
            ans[p] = 1.0 / len(corpus)

    return ans


def sample_pagerank(corpus: dict, damping_factor, n):
    """
    Return PageRank values for each page by sampling `n` pages
    according to transition model, starting with a page at random.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """

    # initialize dict
    ans = {}
    for page in corpus:
        ans[page] = 0

    page = ""
    for i in range(n):
        print(ans)
        # first sample: choose random
        if i == 0:
            page = random.choice(list(corpus))
            ans[page] += 1

        # next sample = previous sample + transition model
        # Chose the next page based on the probabilites resulting from the transition model
        else:
            ts = transition_model(corpus, page, damping_factor)
            rand = random.random()
            s = 0
            # check what page should be visited next based on transition model probabilites and random number
            for k, v in ts.items():
                s += v
                if rand <= s:
                    page = k
                    ans[page] += 1
                    break

    # normalize to 0 - 1
    ans = {k: v / SAMPLES for k, v in ans.items()}
    return ans


def iterate_pagerank(corpus, damping_factor):
    """
    Return PageRank values for each page by iteratively updating
    PageRank values until convergence.

    Return a dictionary where keys are page names, and values are
    their estimated PageRank value (a value between 0 and 1). All
    PageRank values should sum to 1.
    """
    # Initialize ranks dictionary
    N = len(corpus)
    ranks = {page: 1.0 / N for page in corpus}

    while True:
        ranks_old = list(ranks.values())
        # PR(p)
        for p in corpus:
            s = 0
            # PR(i)
            for i in corpus:
                if len(corpus[i]) == 0:
                    # a page that has no links at all should be interpreted as having one linke for every page in the corpus (including itself)
                    s += ranks[i] / N
                elif p in corpus[i]:
                    # PR(i) / NumLinks(i)
                    s += ranks[i] / len(corpus[i])

            ranks[p] = (1.0 - damping_factor) / N + damping_factor * s

        # Abort condition: no value changed more than 0.001
        ranks_new = list(ranks.values())
        t = list(map(lambda x: abs(x[1] - x[0]), zip(ranks_old, ranks_new)))
        if max(t) < 0.001:
            break
    return ranks


if __name__ == "__main__":
    main()
