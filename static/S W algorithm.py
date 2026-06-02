import numpy as np

def smith_waterman_all(seq1, seq2, scoring_matrix, gap_penalty):
    """
    Smith-Waterman局部比对，输出所有最大得分比对并带匹配标记
    """
    m, n = len(seq1), len(seq2)
    score_matrix = np.zeros((m+1, n+1), dtype=int)
    traceback_matrix = [[[] for _ in range(n+1)] for _ in range(m+1)]  # 保存所有回溯方向

    # 填充得分矩阵和回溯方向
    for i in range(1, m+1):
        for j in range(1, n+1):
            match = score_matrix[i-1, j-1] + scoring_matrix.get(seq1[i-1], {}).get(seq2[j-1], -7)
            delete = score_matrix[i-1, j] + gap_penalty
            insert = score_matrix[i, j-1] + gap_penalty
            scores = [0, match, delete, insert]
            best_score = max(scores)

            score_matrix[i,j] = best_score
            # 保存所有得分等于最大值的方向
            directions = []
            if best_score == match:
                directions.append('diag')
            if best_score == delete:
                directions.append('up')
            if best_score == insert:
                directions.append('left')
            traceback_matrix[i][j] = directions

    # 找到最大得分及其所有位置
    max_score = np.max(score_matrix)
    max_positions = list(zip(*np.where(score_matrix == max_score)))

    # 回溯所有最大得分路径
    all_alignments = set()
    for start_i, start_j in max_positions:
        stack = [(start_i, start_j, "", "")]
        while stack:
            i, j, a1, a2 = stack.pop()
            if score_matrix[i,j] == 0 or not traceback_matrix[i][j]:
                # 回溯结束
                all_alignments.add((a1[::-1], a2[::-1]))
                continue
            for direction in traceback_matrix[i][j]:
                if direction == 'diag':
                    stack.append((i-1, j-1, a1 + seq1[i-1], a2 + seq2[j-1]))
                elif direction == 'up':
                    stack.append((i-1, j, a1 + seq1[i-1], a2 + '-'))
                elif direction == 'left':
                    stack.append((i, j-1, a1 + '-', a2 + seq2[j-1]))

    return all_alignments, max_score, score_matrix

def print_alignment(a1, a2):
    """打印带匹配标记的比对结果"""
    match_line = ""
    for x, y in zip(a1, a2):
        if x == y and x != '-':
            match_line += "|"
        else:
            match_line += " "
    print(a1)
    print(match_line)
    print(a2)

def get_scoring_matrix():
    """用户输入自定义替换矩阵"""
    print("请为每个碱基/氨基酸对输入得分（例如 A A 2），输入 'done' 结束输入")
    matrix = {}
    while True:
        inp = input("> ").strip()
        if inp.lower() == 'done':
            break
        try:
            a1, a2, score = inp.split()
            score = int(score)
            if a1 not in matrix:
                matrix[a1] = {}
            matrix[a1][a2] = score
        except:
            print("格式错误，请使用：氨基酸1 氨基酸2 得分")
    return matrix

def main():
    print("=== Smith-Waterman 局部比对算法（输出所有最大得分比对） ===\n")
    seq1 = input("请输入第一条序列（例如 AAG）: ").strip().upper()
    seq2 = input("请输入第二条序列（例如 AGC）: ").strip().upper()

    print("\n是否使用默认核苷酸替换矩阵？(y/n)")
    if input().strip().lower() == 'y':
        scoring_matrix = {
            'A': {'A': 2, 'C': -7, 'G': -5, 'T': -7},
            'C': {'A': -7, 'C': 2, 'G': -7, 'T': -5},
            'G': {'A': -5, 'C': -7, 'G': 2, 'T': -7},
            'T': {'A': -7, 'C': -5, 'G': -7, 'T': 2}
        }
    else:
        scoring_matrix = get_scoring_matrix()

    gap_penalty = int(input("请输入空位罚分（例如 -5）: "))

    alignments, max_score, score_matrix = smith_waterman_all(seq1, seq2, scoring_matrix, gap_penalty)

    print(f"\n最大得分: {max_score}")
    for idx, (a1, a2) in enumerate(alignments, 1):
        print(f"\n比对 {idx}:")
        print_alignment(a1, a2)

    print("\n得分矩阵:")
    print(score_matrix)

if __name__ == "__main__":
    main()
