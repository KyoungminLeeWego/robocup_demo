#!/usr/bin/env python3
"""
BehaviorTree XML을 Mermaid 다이어그램으로 변환
GitHub, VS Code, 웹 브라우저에서 바로 볼 수 있음
"""
import xml.etree.ElementTree as ET
import sys

node_counter = 0


def get_node_id():
    global node_counter
    node_counter += 1
    return f"node{node_counter}"


def xml_to_mermaid(element, parent_id=None, depth=0, max_depth=6):
    """XML을 Mermaid 형식으로 변환"""
    if depth > max_depth:
        return []

    lines = []
    node_name = element.tag

    if node_name in ["root", "include"]:
        for child in element:
            lines.extend(xml_to_mermaid(child, parent_id, depth, max_depth))
        return lines

    # 노드 ID 생성
    node_id = get_node_id()

    # 레이블 생성
    label = node_name
    if "ID" in element.attrib:
        label += f"\\n[{element.attrib['ID']}]"
    if "name" in element.attrib:
        name = element.attrib["name"][:30]
        label += f"\\n{name}"
    if "_while" in element.attrib:
        cond = element.attrib["_while"][:40]
        label += f"\\n?{cond}"

    # 노드 타입별 스타일
    if node_name in ["Sequence", "ReactiveSequence"]:
        lines.append(f'    {node_id}["{label}"]')
        lines.append(f"    style {node_id} fill:#e1f5ff")
    elif node_name == "SubTree":
        lines.append(f"    {node_id}[[{label}]]")
        lines.append(f"    style {node_id} fill:#fff4e1")
    elif node_name in ["IfThenElse", "ScriptCondition"]:
        lines.append(f"    {node_id}{{{label}}}")
        lines.append(f"    style {node_id} fill:#ffe1e1")
    else:
        lines.append(f'    {node_id}["{label}"]')

    # 부모와 연결
    if parent_id:
        lines.append(f"    {parent_id} --> {node_id}")

    # 자식 처리
    for child in element:
        lines.extend(xml_to_mermaid(child, node_id, depth + 1, max_depth))

    return lines


def main():
    if len(sys.argv) < 2:
        print("사용법: python3 bt_to_mermaid.py <xml_file> [max_depth] > output.md")
        sys.exit(1)

    xml_file = sys.argv[1]
    max_depth = int(sys.argv[2]) if len(sys.argv) > 2 else 6

    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()

        print("```mermaid")
        print("graph TD")

        for bt in root.findall(".//BehaviorTree"):
            bt_id = bt.get("ID", "MainTree")
            print(f'    root["{bt_id}"]')
            print(f"    style root fill:#c8e6c9")

            for child in bt:
                lines = xml_to_mermaid(child, "root", 0, max_depth)
                for line in lines:
                    print(line)

        print("```")

    except Exception as e:
        print(f"에러: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
