#!/usr/bin/env python3

import subprocess
import time
import os
import signal

# --- 사용자 설정 부분 ---
# 사용자의 myAGV 라이더와 모터를 켜는 roslaunch 명령어를 입력하세요.
LIDAR_LAUNCH_CMD = "roslaunch myagv_odometry myagv_active.launch"

# 사용자의 gmapping을 켜는 roslaunch 명령어를 입력하세요.
GMAPPING_LAUNCH_CMD = "roslaunch myagv_slam myagv_gmapping.launch"

# 자동 탐색을 위한 explore_lite 실행 명령어입니다. (보통 수정 불필요)
EXPLORER_LAUNCH_CMD = "roslaunch explore_lite explore.launch"

# 저장될 지도의 전체 경로와 파일 이름을 지정하세요.
# '~'는 홈 디렉토리를 의미합니다.
MAP_SAVE_PATH = "~/my_map"
# -------------------------


def main():
    lidar_process = None
    gmapping_process = None
    explorer_process = None

    try:
        # 1. 로봇 드라이버(LIDAR 포함) 노드 실행
        print(">>> 1. 로봇 드라이버와 LIDAR를 시작합니다...")
        # preexec_fn=os.setsid는 프로세스 그룹을 만들어, 종료시 자식 프로세스까지 모두 종료되게 합니다.
        lidar_process = subprocess.Popen(LIDAR_LAUNCH_CMD, shell=True, preexec_fn=os.setsid)
        time.sleep(5) # 노드가 완전히 켜질 때까지 잠시 대기

        # 2. gmapping SLAM 노드 실행
        print(">>> 2. gmapping SLAM을 시작합니다...")
        gmapping_process = subprocess.Popen(GMAPPING_LAUNCH_CMD, shell=True, preexec_fn=os.setsid)
        time.sleep(5) # gmapping이 토픽을 구독할 때까지 잠시 대기

        # 3. 자동 탐색 노드 실행
        print(">>> 3. 자동 탐색을 시작합니다...")
        explorer_process = subprocess.Popen(EXPLORER_LAUNCH_CMD, shell=True, preexec_fn=os.setsid)
        time.sleep(2)

        # 4. 사용자가 Enter를 누를 때까지 대기
        print("\n" + "="*50)
        print("✅ 로봇이 자동으로 맵을 생성하고 있습니다.")
        print("   매핑을 중지하고 지도를 저장하려면 Enter 키를 누르세요.")
        print("="*50)
        input()

        # 5. 자동 탐색 노드 종료
        print("\n>>> 자동 탐색을 중지합니다...")
        os.killpg(os.getpgid(explorer_process.pid), signal.SIGTERM)
        explorer_process.wait() # 프로세스가 완전히 종료될 때까지 대기
        print("   탐색 중지 완료.")
        time.sleep(2)

        # 6. 맵 저장
        print(f">>> 생성된 지도를 '{MAP_SAVE_PATH}' 경로에 저장합니다...")
        map_saver_cmd = f"rosrun map_server map_saver -f {os.path.expanduser(MAP_SAVE_PATH)}"
        subprocess.run(map_saver_cmd, shell=True, check=True)
        print(f"   지도 저장 완료! ({MAP_SAVE_PATH}.yaml, {MAP_SAVE_PATH}.pgm)")

    except KeyboardInterrupt:
        print("\n사용자에 의해 프로그램이 중단되었습니다.")
    except Exception as e:
        print(f"\n오류가 발생했습니다: {e}")
    finally:
        # 7. 모든 프로세스 종료 (정상 종료 및 오류 발생 시 모두 실행)
        print("\n>>> 모든 관련 노드를 종료합니다...")
        if explorer_process:
            try:
                os.killpg(os.getpgid(explorer_process.pid), signal.SIGTERM)
            except ProcessLookupError:
                pass
        if gmapping_process:
            try:
                os.killpg(os.getpgid(gmapping_process.pid), signal.SIGTERM)
            except ProcessLookupError:
                pass
        if lidar_process:
            try:
                os.killpg(os.getpgid(lidar_process.pid), signal.SIGTERM)
            except ProcessLookupError:
                pass
       
        print("✨ 모든 작업이 완료되었습니다.")


if __name__ == '__main__':
    main()
