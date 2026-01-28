#!/usr/bin/env python3
"""
BehaviorTree XML을 텍스트 트리로 시각화
라이선스 문제 없이 트리 구조 확인 가능
"""
import xml.etree.ElementTree as ET
import sys
import os


# 색상 코드 (터미널 지원 시)
class Colors:
    HEADER = "\033[95m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    ENDC = "\033[0m"
    BOLD = "\033[1m"


def print_tree(element, indent=0, max_depth=10, is_last=False, prefix=""):
    """XML 요소를 트리 형태로 출력"""
    if indent > max_depth:
        return

    node_name = element.tag

    # 트리 연결선
    if indent > 0:
        connector = "└── " if is_last else "├── "
        line_prefix = prefix + connector
    else:
        line_prefix = ""

    # 노드 타입별 색상
    if node_name in ["Sequence", "ReactiveSequence", "Selector", "Parallel"]:
        color = Colors.BLUE
    elif node_name in ["SubTree", "BehaviorTree"]:
        color = Colors.CYAN
    elif node_name in ["IfThenElse", "ScriptCondition"]:
        color = Colors.YELLOW
    elif "Locate" in node_name or "Cam" in node_name:
        color = Colors.GREEN
    else:
        color = Colors.ENDC

    # 중요 속성 추출
    attrs = []
    if "ID" in element.attrib:
        attrs.append(f"{Colors.BOLD}ID={element.attrib['ID']}{Colors.ENDC}")
    if "name" in element.attrib:
        name = element.attrib["name"][:50]  # 길이 제한
        attrs.append(f'name="{name}"')
    if "_while" in element.attrib:
        cond = element.attrib["_while"][:60]
        attrs.append(f'{Colors.YELLOW}_while="{cond}"{Colors.ENDC}')

    # 다른 파라미터들 (간략하게)
    other_params = []
    for key, value in element.attrib.items():
        if key not in ["ID", "name", "_while", "_autoremap"]:
            if len(other_params) < 3:  # 최대 3개만
                other_params.append(f"{key}={value}")
    if other_params:
        attrs.append(", ".join(other_params))

    attr_str = f" [{', '.join(attrs)}]" if attrs else ""

    # 출력
    if node_name not in ["root", "include"]:
        print(f"{line_prefix}{color}{node_name}{Colors.ENDC}{attr_str}")

    # 자식 노드 재귀 출력
    children = list(element)
    for i, child in enumerate(children):
        is_last_child = i == len(children) - 1
        child_prefix = prefix + ("    " if is_last else "│   ") if indent > 0 else ""
        if node_name not in ["root"]:
            print_tree(child, indent + 1, max_depth, is_last_child, child_prefix)
        else:
            print_tree(child, indent, max_depth, is_last_child, prefix)


def print_summary(root):
    """트리 요약 정보"""
    all_nodes = root.findall(".//*")
    node_types = {}
    for node in all_nodes:
        tag = node.tag
        node_types[tag] = node_types.get(tag, 0) + 1

    print(f"\n{Colors.HEADER}{'='*80}")
    print("트리 요약")
    print(f"{'='*80}{Colors.ENDC}")
    print(f"총 노드 수: {len(all_nodes)}")
    print(f"\n노드 타입별 개수:")
    for tag, count in sorted(node_types.items(), key=lambda x: -x[1])[:10]:
        print(f"  {tag}: {count}")


def main():
    if len(sys.argv) < 2:
        print(f"{Colors.HEADER}사용법:{Colors.ENDC}")
        print("  python3 visualize_tree.py <xml_file_path> [max_depth] [--summary]")
        print(f"\n{Colors.HEADER}예시:{Colors.ENDC}")
        print("  python3 visualize_tree.py src/brain/behavior_trees/game.xml")
        print("  python3 visualize_tree.py src/brain/behavior_trees/game.xml 5")
        print("  python3 visualize_tree.py src/brain/behavior_trees/game.xml 10 --summary")
        sys.exit(1)

    xml_file = sys.argv[1]
    max_depth = 10
    show_summary = False

    for arg in sys.argv[2:]:
        if arg == "--summary":
            show_summary = True
        elif arg.isdigit():
            max_depth = int(arg)

    try:
        tree = ET.parse(xml_file)
        root = tree.getroot()

        print(f"\n{Colors.HEADER}{'='*80}")
        print(f"Behavior Tree: {os.path.basename(xml_file)}")
        print(f"{'='*80}{Colors.ENDC}\n")

        # BehaviorTree 태그 찾기
        bt_found = False
        for bt in root.findall(".//BehaviorTree"):
            bt_found = True
            bt_id = bt.get("ID", "Unknown")
            print(f"{Colors.BOLD}{Colors.CYAN}BehaviorTree ID: {bt_id}{Colors.ENDC}")
            print(f"{Colors.BLUE}{'─'*80}{Colors.ENDC}")
            for child in bt:
                print_tree(child, 0, max_depth)
            print()

        if not bt_found:
            print(f"{Colors.RED}BehaviorTree 노드를 찾을 수 없습니다.{Colors.ENDC}")

        if show_summary:
            print_summary(root)

    except ET.ParseError as e:
        print(f"{Colors.RED}XML 파싱 에러: {e}{Colors.ENDC}")
    except FileNotFoundError:
        print(f"{Colors.RED}파일을 찾을 수 없습니다: {xml_file}{Colors.ENDC}")
    except Exception as e:
        print(f"{Colors.RED}에러 발생: {e}{Colors.ENDC}")


if __name__ == "__main__":
    main()
