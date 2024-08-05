import time


def get_game_time():
    """
    将现实时间转换为游戏时间
    :param real_time: struct_time 表示的当前时间
    :return: 游戏时间（小时，分钟）
    """
    current_time = time.time() + 8 * 3600
    real_time = time.gmtime(current_time)
    # 给定的参考时间
    reference_real_hour = 23
    reference_real_minute = 18
    reference_real_second = 46

    reference_game_hour = 7
    reference_game_minute = 30

    # 计算给定时间和参考时间的总秒数
    real_total_seconds = real_time.tm_hour * 3600 + real_time.tm_min * 60 + real_time.tm_sec
    reference_real_total_seconds = reference_real_hour * 3600 + reference_real_minute * 60 + reference_real_second

    # 计算参考时间到当前时间的秒数差异
    time_difference_seconds = real_total_seconds - reference_real_total_seconds

    # 将秒数差异转换为游戏时间的分钟数差异
    game_time_difference_minutes = (time_difference_seconds / 3600) * 24 * 60

    # 计算当前游戏时间的总分钟数
    reference_game_total_minutes = reference_game_hour * 60 + reference_game_minute
    current_game_total_minutes = reference_game_total_minutes + game_time_difference_minutes

    # 将总分钟数转换为小时和分钟
    game_hour = int(current_game_total_minutes // 60) % 24
    game_minute = int(current_game_total_minutes % 60)

    return game_hour, game_minute


def is_night():
    """
    判断当前游戏时间是否为晚上
    游戏时间从20:00到8:00为晚上
    """
    game_hour, _ = get_game_time()
    if game_hour >= 20 or game_hour < 8:
        return True
    return False
