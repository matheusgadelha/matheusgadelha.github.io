import argparse
import os
import re
from html import escape
from typing import List

import markdown


def parse_experience(experience_md: str) -> List[str]:
    pattern = r":::job\s*(.*?)\s*:::"
    matches = re.findall(pattern, experience_md, re.DOTALL | re.MULTILINE)

    experiences = []

    for match in matches:
        md = markdown.markdown(match)
        # for every img tag in md string, make max-width 150px
        md = re.sub(r"<img", "<img class='float-left'", md)

        # wrap md in article tag
        md = f"<article>{md}</article>"

        experiences.append(md)

    return experiences


def parse_techtransfer(techtransfers_md: str) -> List[str]:
    pattern = r":::tech\s*(.*?)\s*:::"
    matches = re.findall(pattern, techtransfers_md, re.DOTALL | re.MULTILINE)

    techtransfers = []

    for match in matches:
        # select venue by finding [[[venue]]] in match and then remove it
        venue_pattern = r"\[\[\[(.*?)\]\]\]"
        venue_match = re.search(venue_pattern, match)
        venue_name = ""
        if venue_match:
            venue_name = venue_match.group(1)
            match = re.sub(venue_pattern, "", match)

        # select project page link by finding [[Project Page](link)] and then remove it
        # IMPORTANT: [[Project Page]... is a string, not something we will capture!
        project_link_pattern = r"\[\[Project Page\]\((.*?)\)\]"
        project_link_match = re.search(project_link_pattern, match)
        project_link = ""
        project_tag = ""
        if project_link_match:
            project_link = project_link_match.group(1)
            match = re.sub(project_link_pattern, "", match)
            project_tag = f'<a href={project_link}><i class="fa-solid fa-globe"></i></a>'

        # select project page link by finding [[Pre-print](link)] and then remove it
        # IMPORTANT: [[Pre-print]... is a string, not something we will capture!
        preprint_link_pattern = r"\[\[Pre-print\]\((.*?)\)\]"
        preprint_link_match = re.search(preprint_link_pattern, match)
        preprint_link = ""
        preprint_tag = ""
        if preprint_link_match:
            preprint_link = preprint_link_match.group(1)
            match = re.sub(preprint_link_pattern, "", match)
            preprint_tag = f'<a href={preprint_link}><i class="fa-solid fa-file-pdf"></i></a>'

        md = markdown.markdown(match)
        # for every img tag in md string, make max-width 150px
        md = re.sub(r"<img", "<img class='float-left'", md)

        header_tag = (
            f'<header class="card-header"><span class="venue">{venue_name}</span>'
            f'<span class="card-links">{preprint_tag} &nbsp;&nbsp;&nbsp; {project_tag}</span></header>'
            if venue_name or preprint_tag or project_tag
            else ""
        )

        # wrap md in article tag
        md = (
            f'<article class="tech-card">\n'
            f"{header_tag}\n"
            f'<div class="card-body">\n{md}\n</div>\n'
            f"</article>\n\n"
        )

        techtransfers.append(md)

    return techtransfers



def parse_papers(papers_md: str) -> List[str]:
    pattern = r":::paper\s*(.*?)\s*:::"
    matches = re.findall(pattern, papers_md, re.DOTALL | re.MULTILINE)

    papers = []

    for match in matches:
        # Optional comma-separated themes; preserve their order and remove duplicates.
        theme_pattern = r"^[ \t]*Themes:[ \t]*(.*)$"
        theme_lines = re.findall(theme_pattern, match, re.MULTILINE)
        names = (item.strip() for line in theme_lines for item in line.split(","))
        themes = dict.fromkeys(filter(None, names))
        match = re.sub(theme_pattern, "", match, flags=re.MULTILINE)
        theme_tags = ""
        if themes:
            items = "".join(f"<li>{escape(name)}</li>" for name in themes)
            theme_tags = f'<ul class="paper-themes" role="list" aria-label="Research themes">{items}</ul>'

        # select venue by finding [[[venue]]] in match and then remove it
        venue_pattern = r"\[\[\[(.*?)\]\]\]"
        venue_match = re.search(venue_pattern, match)
        venue_name = ""
        if venue_match:
            venue_name = venue_match.group(1)
            match = re.sub(venue_pattern, "", match)

        # select project page link by finding [[Project Page](link)] and then remove it
        # IMPORTANT: [[Project Page]... is a string, not something we will capture!
        project_link_pattern = r"\[\[Project Page\]\((.*?)\)\]"
        project_link_match = re.search(project_link_pattern, match)
        project_link = ""
        project_tag = ""
        if project_link_match:
            project_link = project_link_match.group(1)
            match = re.sub(project_link_pattern, "", match)
            project_tag = f'<a href={project_link}><i class="fa-solid fa-globe"></i></a>'

        # select project page link by finding [[Pre-print](link)] and then remove it
        # IMPORTANT: [[Pre-print]... is a string, not something we will capture!
        preprint_link_pattern = r"\[\[Pre-print\]\((.*?)\)\]"
        preprint_link_match = re.search(preprint_link_pattern, match)
        preprint_link = ""
        preprint_tag = ""
        if preprint_link_match:
            preprint_link = preprint_link_match.group(1)
            match = re.sub(preprint_link_pattern, "", match)
            preprint_tag = f'<a href={preprint_link}><i class="fa-solid fa-file-pdf"></i></a>'

        md = markdown.markdown(match, extensions=['md_in_html'])
        # for every img or video tag in md string, add float-left class
        md = re.sub(r"<img", "<img class='float-left'", md)
        md = re.sub(r"<video", "<video class='float-left'", md)

        # Keep all text and tags together beside the leading thumbnail.
        media = re.match(r"(<p>\s*<img\b[^>]*>\s*</p>|<video\b.*?</video>)\s*", md, re.DOTALL)
        card_content = f'<div class="paper-copy">{md[media.end():] if media else md}\n{theme_tags}</div>'
        if media:
            card_content = f'<div class="paper-media">{media.group(1)}</div>\n{card_content}'

        header_tag = (
            f'<header class="card-header"><span class="venue">{venue_name}</span>'
            f'<span class="card-links">{preprint_tag} &nbsp;&nbsp;&nbsp; {project_tag}</span></header>'
            if venue_name or preprint_tag or project_tag
            else ""
        )

        # wrap md in article tag
        md = (
            f'<article class="paper-card">\n'
            f"{header_tag}\n"
            f'<div class="card-body">\n{card_content}\n</div>\n'
            f"</article>\n\n"
        )

        papers.append(md)

    return papers


def parse_interns(interns_md: str) -> List[str]:
    pattern = r":::intern\s*(.*?)\s*:::"
    matches = re.findall(pattern, interns_md, re.DOTALL | re.MULTILINE)

    interns = []

    for match in matches:
        lines = match.strip().splitlines()
        main_lines = [l for l in lines if not l.strip().startswith("now at")]
        now_at_lines = [l.strip()[len("now at"):].strip() for l in lines if l.strip().startswith("now at")]

        main_md = markdown.markdown(" ".join(main_lines).strip())
        main_md = re.sub(r"^<p>(.*)</p>$", r"\1", main_md, flags=re.DOTALL)

        if now_at_lines:
            now_at_md = markdown.markdown(now_at_lines[0])
            now_at_md = re.sub(r"^<p>(.*)</p>$", r"\1", now_at_md, flags=re.DOTALL)
            interns.append(f"<li>{main_md}<br><small>now at {now_at_md}</small></li>")
        else:
            interns.append(f"<li>{main_md}</li>")

    return interns


arg_parser = argparse.ArgumentParser(
    description="Compile webpage contents into html file"
)
arg_parser.add_argument("template", type=str, help="Template file to use")

presentation_md = os.path.join("content", "presentation.md")
tt_preamble_md = os.path.join("content", "tt_preamble.md")
experience_md = os.path.join("content", "experience.md")
techtransfer_md = os.path.join("content", "techtransfer.md")
papers_md = os.path.join("content", "papers.md")
service_md = os.path.join("content", "service.md")
interns_md = os.path.join("content", "interns.md")

if __name__ == "__main__":
    args = arg_parser.parse_args()

    with open(args.template, "r") as f:
        template = f.read()

    with open(presentation_md, "r") as f:
        presentation = f.read()

    with open(tt_preamble_md, "r") as f:
        tt_preamble = f.read()

    with open(experience_md, "r") as f:
        experience = f.read()

    with open(techtransfer_md, "r") as f:
        techtransfer = f.read()

    with open(papers_md, "r") as f:
        papers = f.read()

    with open(service_md, "r") as f:
        service = f.read()

    with open(interns_md, "r") as f:
        interns = f.read()

    presentation_html = markdown.markdown(presentation)
    tt_preable_html = markdown.markdown(tt_preamble)
    service_html = markdown.markdown(service)

    experience_html_list = parse_experience(experience)
    experience_html = "\n".join(experience_html_list)

    techtransfer_html_list = parse_techtransfer(techtransfer)
    techtransfer_html = "\n".join(techtransfer_html_list)

    papers_html_list = parse_papers(papers)
    papers_html = "\n".join(papers_html_list)

    interns_html_list = parse_interns(interns)
    interns_html_column1 = "\n".join(interns_html_list[0::3])
    interns_html_column2 = "\n".join(interns_html_list[1::3])
    interns_html_column3 = "\n".join(interns_html_list[2::3])

    with open("index.html", "w") as f:
        f.write(
            template.format(
                presentation=presentation_html,
                tt_preamble=tt_preable_html,
                experience=experience_html,
                papers=papers_html,
                techtransfers=techtransfer_html,
                service=service_html,
                interns_column1=interns_html_column1,
                interns_column2=interns_html_column2,
                interns_column3=interns_html_column3,
            )
        )
