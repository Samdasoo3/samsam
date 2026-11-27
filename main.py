import time
import json
import math
from pathlib import Path



# MAC 연산 함수
def mac(pattern, filter_data):
    total = 0.0

    n = len(pattern)

    for i in range(n):
        for j in range(n):
            total += pattern[i][j] * filter_data[i][j]

    return total



# 보너스 1: 2차원 리스트를 1차원 리스트로 변환
# 예: [[0, 1], [1, 0]] -> [0, 1, 1, 0]
def flatten_matrix(matrix):
    flat = []
    for row in matrix:
        for value in row:
            flat.append(value)
    return flat


# 보너스 1: 1차원 리스트에서 수행하는 MAC 연산
def mac_1d(flat_pattern, flat_filter):
    if len(flat_pattern) != len(flat_filter):
        raise ValueError("1차원 패턴과 필터의 길이가 다릅니다.")

    total = 0.0
    for i in range(len(flat_pattern)):
        total += flat_pattern[i] * flat_filter[i]
    return total


# 보너스 1: 변환 시간을 제외하고 같은 횟수로 성능 비교
# 각 함수 호출을 똑같이 repeat회 실행하여, 호출 1회의 평균 시간(ms)을 구함
def benchmark_function(func, pattern, filter_data, repeat=1000):
    start = time.perf_counter()
    for _ in range(repeat):
        func(pattern, filter_data)
    end = time.perf_counter()
    return (end - start) / repeat * 1000


# MAC 점수 판정 함수
def decide(score_cross, score_x):
    epsilon = 1e-9

    if abs(score_cross - score_x) < epsilon:
        return "UNDECIDED"

    elif score_cross > score_x:
        return "Cross"

    else:
        return "X"



# MAC 연산 시간 측정 함수
def measure_mac_time(pattern, filter_data, repeat=10):
    total_time = 0.0

    for i in range(repeat):
        start = time.perf_counter()

        mac(pattern, filter_data)

        end = time.perf_counter()

        elapsed = end - start
        total_time += elapsed

    average_ms = (total_time / repeat) * 1000

    return average_ms



# 보너스 2: N x N 십자가(Cross)와 X 패턴 자동 생성
# 짝수 크기는 n//2 위치를 십자가의 중심으로 사용
# pattern_type: "Cross" 또는 "X"
def generate_pattern(n, pattern_type):
    if not isinstance(n, int) or isinstance(n, bool) or n < 3:
        raise ValueError("패턴 크기 N은 3 이상의 정수여야 합니다.")
    if pattern_type not in ("Cross", "X"):
        raise ValueError("패턴 종류는 Cross 또는 X여야 합니다.")

    matrix = []
    center = n // 2
    for i in range(n):
        row = []
        for j in range(n):
            if pattern_type == "Cross":
                filled = (i == center or j == center)
            else:
                filled = (i == j or i + j == n - 1)
            row.append(1.0 if filled else 0.0)
        matrix.append(row)
    return matrix


def print_generated_pattern(matrix):
    for row in matrix:
        print(" ".join(str(int(value)) for value in row))


# 3x3 배열을 입력받는 함수
def input_matrix(name):
    matrix = []

    print(f"\n{name} (3줄 입력)")

    for i in range(3):
        while True:
            text = input(f"{i + 1}번째 행: ")
            values = text.split()

            if len(values) != 3:
                print("입력 형식 오류: 숫자 3개를 입력하세요.")
                continue

            try:
                row = []

                for value in values:
                    row.append(float(value))

            except ValueError:
                print("입력 오류: 숫자만 입력하세요.")
                continue

            matrix.append(row)
            break

    return matrix




# 모드 1: 사용자 입력 (자동 생성 패턴 재활용 가능)
def run_manual_mode():
    print("\n=== 사용자 입력 모드 ===")
    print("1. 필터 A/B와 패턴을 직접 입력")
    print("2. 십자가/X 3x3 패턴 자동 생성 사용 (보너스)")

    while True:
        source = input("입력 방식 선택 (1/2): ").strip()
        if source in ("1", "2"):
            break
        print("입력 오류: 1 또는 2를 입력하세요.")

    if source == "1":
        filter_a = input_matrix("필터 A")
        print("필터 A 저장 완료!")
        filter_b = input_matrix("필터 B")
        print("필터 B 저장 완료!")
        input_pattern = input_matrix("패턴")
        print("패턴 저장 완료!")
    else:
        filter_a = generate_pattern(3, "Cross")
        filter_b = generate_pattern(3, "X")
        print("Cross 필터(A), X 필터(B) 생성 완료!")
        while True:
            selected = input("생성할 입력 패턴 (1 Cross / 2 X): ").strip()
            if selected in ("1", "2"):
                break
            print("입력 오류: 1 또는 2를 입력하세요.")
        name = "Cross" if selected == "1" else "X"
        input_pattern = generate_pattern(3, name)
        print(f"자동 생성 패턴 ({name}):")
        print_generated_pattern(input_pattern)

    score_a = mac(input_pattern, filter_a)
    score_b = mac(input_pattern, filter_b)
    print("\n=== MAC 연산 결과 ===")
    print("A 점수:", score_a)
    print("B 점수:", score_b)

    result = decide(score_a, score_b)
    if result == "Cross":
        result = "A"
    elif result == "X":
        result = "B"
    print("최종 판정:", result)

    time_a = measure_mac_time(input_pattern, filter_a)
    time_b = measure_mac_time(input_pattern, filter_b)
    print("\n=== 성능 분석 ===")
    print(f"A 필터 평균 시간: {time_a:.6f} ms")
    print(f"B 필터 평균 시간: {time_b:.6f} ms")


# JSON 라벨을 표준 라벨로 변환하는 함수
def normalize_label(label):

    if not isinstance(label, str):
        raise ValueError("라벨은 문자열이어야 합니다.")

    label = label.strip().lower()

    if label == "+" or label == "cross":
        return "Cross"

    elif label == "x":
        return "X"

    else:
        raise ValueError(f"알 수 없는 라벨: {label}")




# 배열 크기와 숫자 검증 함수
def validate_matrix(matrix, n, name):

    if not isinstance(matrix, list) or len(matrix) != n:
        raise ValueError(f"{name}: 행 개수 오류 (필요: {n}개)")

    for i in range(n):
        row = matrix[i]

        if not isinstance(row, list) or len(row) != n:
            raise ValueError(f"{name}: {i + 1}번째 행 열 개수 오류")

        for j in range(n):
            value = row[j]

            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(
                    f"{name}: [{i}][{j}] 위치에 숫자가 아닌 값이 있습니다."
                )
            if not math.isfinite(value):
                raise ValueError(
                    f"{name}: [{i}][{j}] 위치에 유한하지 않은 값이 있습니다."
                )

    return True




# 크기별 MAC 성능 분석 함수
def show_performance_table(filters):

    print("\n=== 크기별 성능 분석 (평균/10회) ===")
    print(f"{'Size':<10}{'Avg(ms)':>16}{'MAC(N^2)':>14}")

    for n in [3, 5, 13, 25]:

        if n == 3:
            # 보너스 패턴 생성기를 기본 성능 분석에도 재활용
            matrix = generate_pattern(3, "Cross")

        else:
            if not isinstance(filters, dict):
                print(f"{n}x{n}: 필터 목록 구조 오류")
                continue

            filter_key = f"size_{n}"
            filter_group = filters.get(filter_key)

            if not isinstance(filter_group, dict):
                print(f"{n}x{n}: 필터 없음")
                continue

            matrix = filter_group.get("cross")

        try:
            validate_matrix(matrix, n, "성능 측정용 필터")

            average_ms = measure_mac_time(
                matrix, matrix, repeat=10
            )

            operations = n * n
            size_text = f"{n}x{n}"

            print(
                f"{size_text:<10}"
                f"{average_ms:>16.6f}"
                f"{operations:>14}"
            )

        except (ValueError, TypeError, OverflowError, IndexError) as error:
            print(f"{n}x{n}: 성능 측정 실패 - {error}")





# JSON 데이터 구조 확인 함수
def inspect_json_data():

    try:
        with (Path(__file__).resolve().parent / "data.json").open("r", encoding="utf-8-sig") as file:
            data = json.load(file)

    except FileNotFoundError:
        print("파일 오류: data.json을 찾을 수 없습니다.")
        return

    except (json.JSONDecodeError, UnicodeError, OSError) as error:
        print("JSON 파일 읽기 오류:", error)
        return

    if not isinstance(data, dict):
        print("구조 오류: 최상위 데이터가 딕셔너리가 아닙니다.")
        return

    print("\n=== JSON 구조 확인 ===")

    print("최상위 키:", list(data.keys()))

    filters = data.get("filters")
    patterns = data.get("patterns")

    if isinstance(filters, dict):
        print("필터 키:", list(filters.keys()))
    else:
        print("필터 구조 오류: filters를 확인하세요.")

    
    
    if isinstance(patterns, dict):
        print("패턴 개수:", len(patterns))

        total_tests = 0
        passed_tests = 0
        failures = []

        print("\n=== 패턴별 필터 연결 ===")

        
        for case_id, case_data in patterns.items():

            total_tests += 1

            try:
                # 1. 패턴 키 분석
                parts = case_id.split("_")

                if len(parts) != 3 or parts[0] != "size":
                    raise ValueError("패턴 키 형식 오류")

                if not parts[1].isdigit() or not parts[2].isdigit():
                    raise ValueError("크기 또는 패턴 번호 오류")

                n = int(parts[1])
                filter_key = f"size_{n}"

                # 2. 필터 찾기
                if not isinstance(filters, dict) or filter_key not in filters:
                    raise ValueError(f"{filter_key} 필터가 없습니다.")

                filter_group = filters[filter_key]

                if not isinstance(filter_group, dict):
                    raise ValueError("필터 구조 오류")

                # 3. 패턴과 expected 가져오기
                if not isinstance(case_data, dict):
                    raise ValueError("패턴 데이터 구조 오류")

                pattern_matrix = case_data.get("input")
                expected = normalize_label(case_data.get("expected"))

                # 4. 필터 라벨 정규화
                normalized_filters = {}

                for raw_name, matrix in filter_group.items():
                    standard_name = normalize_label(raw_name)

                    if standard_name in normalized_filters:
                        raise ValueError("필터 라벨 중복")

                    normalized_filters[standard_name] = matrix

                if "Cross" not in normalized_filters or "X" not in normalized_filters:
                    raise ValueError("Cross 또는 X 필터 누락")

                # 5. 배열 크기와 숫자 검증
                validate_matrix(pattern_matrix, n, "입력 패턴")
                validate_matrix(normalized_filters["Cross"], n, "Cross 필터")
                validate_matrix(normalized_filters["X"], n, "X 필터")

                # 6. MAC 점수 계산
                score_cross = mac(pattern_matrix, normalized_filters["Cross"])
                score_x = mac(pattern_matrix, normalized_filters["X"])

                # 7. 결과 판정
                result = decide(score_cross, score_x)

                # 8. expected와 비교
                if result == expected:
                    status = "PASS"
                else:
                    status = "FAIL"

                # 9. 결과 출력
                print(f"\n--- {case_id} ---")
                print(f"Cross 점수: {score_cross}")
                print(f"X 점수: {score_x}")
                print(f"판정: {result} | expected: {expected} | {status}")

                
                if status == "PASS":
                    passed_tests += 1

                else:
                    if result == "UNDECIDED":
                        reason = "동점 처리 (UNDECIDED)"

                    else:
                        reason = (
                            f"판정 불일치 "
                            f"(판정: {result}, expected: {expected})"
                        )

                    failures.append((case_id, reason))
                    print("실패 사유:", reason)


            
            except (ValueError, TypeError, OverflowError) as error:

                reason = f"데이터/스키마 오류: {error}"

                failures.append((case_id, reason))

                print(f"\n--- {case_id} ---")
                print(f"FAIL ({reason})")



        show_performance_table(filters)
    
        # 전체 결과 요약 출력
        print("\n=== 결과 요약 ===")

        print("총 테스트:", total_tests, "개")
        print("통과:", passed_tests, "개")
        print("실패:", len(failures), "개")

        if len(failures) > 0:

            print("\n실패 케이스:")

            for case_id, reason in failures:
                print(f"- {case_id}: {reason}")

        else:
            print("실패 케이스: 없음")


    else:
        print("패턴 구조 오류: patterns를 확인하세요.")





# 보너스 과제: 임의 크기 생성 및 2차원/1차원 MAC 성능 비교
def run_bonus_mode():
    print("\n=== 보너스: 패턴 자동 생성 + MAC 최적화 비교 ===")
    print("N은 3~101 범위의 정수로 입력하세요.")

    while True:
        text = input("패턴 크기 N: ").strip()
        try:
            n = int(text)
            if not 3 <= n <= 101:
                print("입력 오류: 3부터 101 사이의 정수를 입력하세요.")
                continue
            break
        except ValueError:
            print("입력 오류: 정수를 입력하세요.")

    cross = generate_pattern(n, "Cross")
    x_pattern = generate_pattern(n, "X")
    print(f"\n{n}x{n} Cross 및 X 패턴 자동 생성 완료")
    if n <= 9:
        print("\n[Cross 패턴]")
        print_generated_pattern(cross)
        print("\n[X 패턴]")
        print_generated_pattern(x_pattern)
    else:
        print("크기가 커서 행렬 전체 출력은 생략합니다.")
    if n % 2 == 0:
        print("참고: 짝수 N에서는 n//2번째 행과 열을 십자가 중심으로 사용합니다.")

    print("\n[자동 생성 패턴의 MAC 판정]")
    for label, pattern in (("Cross", cross), ("X", x_pattern)):
        score_cross = mac(pattern, cross)
        score_x = mac(pattern, x_pattern)
        predicted = decide(score_cross, score_x)
        print(f"{label}: Cross={score_cross:.6f}, X={score_x:.6f}, 판정={predicted}")

    print("\n[2차원 vs 1차원 MAC 연산 성능 비교]")
    print("동일한 입력, 각 방식 1000회 반복 / 평균 ms (배열 변환 시간 제외)")
    print(f"{'크기':<10}{'2D(ms)':>12}{'1D(ms)':>12}{'비율(2D/1D)':>16}{'일치':>8}")

    sizes = [3, 5, 13, 25]
    if n not in sizes:
        sizes.append(n)
    for size in sizes:
        pattern = generate_pattern(size, "Cross")
        filter_data = generate_pattern(size, "X")
        # 변환 시간은 측정 구간에서 제외 (같은 연산만 비교)
        flat_pattern = flatten_matrix(pattern)
        flat_filter = flatten_matrix(filter_data)
        score_2d = mac(pattern, filter_data)
        score_1d = mac_1d(flat_pattern, flat_filter)
        matches = abs(score_2d - score_1d) < 1e-9
        avg_2d = benchmark_function(mac, pattern, filter_data)
        avg_1d = benchmark_function(mac_1d, flat_pattern, flat_filter)
        ratio = avg_2d / avg_1d if avg_1d > 0 else float("inf")
        size_text = f"{size}x{size}"
        print(f"{size_text:<10}{avg_2d:>12.6f}{avg_1d:>12.6f}{ratio:>16.2f}{'OK' if matches else 'FAIL':>8}")

    print("* 비율이 1보다 크면 1D 방식의 함수 호출 시간이 더 짧게 측정된 것입니다.")
    print("* 파이썬 실행 상태에 따라 1D가 항상 더 빠른 것은 아닙니다.")
    print("* 리스트 변환 자체에 필요한 시간은 제외한 비교입니다.")


# 메인 메뉴
def main():

    while True:

        print("\n=== Mini NPU Simulator ===")
        print("\n[모드 선택]")
        print("1. 사용자 입력 (3x3)")
        print("2. data.json 분석")
        print("3. 보너스: 자동 생성 및 1D/2D 성능 비교")
        print("0. 종료")

        choice = input("선택: ").strip()

        if choice == "1":
            run_manual_mode()
            break

        elif choice == "2":
            inspect_json_data()
            break

        elif choice == "3":
            run_bonus_mode()
            break

        elif choice == "0":
            print("프로그램을 종료합니다.")
            break

        else:
            print("입력 오류: 0, 1, 2, 3 중 하나를 선택하세요.")


# 프로그램 시작
if __name__ == "__main__":
    main()



