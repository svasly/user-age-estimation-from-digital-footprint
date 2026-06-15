
def prepare_features(users_df, visits_df, ads_df, surf_df, device_df, cloud_df):
    # Агрегация логов посещений
    p_site = visits_df.pivot_table(index='user_id', columns='website_category', values='session_id', aggfunc='count', fill_value=0)
    p_site = p_site.div(p_site.sum(axis=1), axis=0)

    p_time = visits_df.pivot_table(index='user_id', columns='daytime', values='session_id', aggfunc='count', fill_value=0)
    p_time = p_time.div(p_time.sum(axis=1), axis=0)

    v_features = p_site.merge(p_time, on='user_id', how='inner').reset_index()

    # Очистка профилей от дубликатов user_id
    u_cleaned = users_df.drop_duplicates(subset=['user_id']).reset_index(drop=True)
    a_cleaned = ads_df.drop_duplicates(subset=['user_id']).reset_index(drop=True)

    # Ручное кодирование порядковых и бинарных признаков
    a_cleaned['ads_activity'] = a_cleaned['ads_activity'].map({'очень редко': 0, 'редко': 1, 'умеренно': 2, 'часто': 3, 'очень часто': 4})
    s_encoded = surf_df.copy()
    s_encoded['surf_depth'] = s_encoded['surf_depth'].map({'поверхностно': 0, 'средне': 1, 'глубоко': 2})
    c_encoded = cloud_df.copy()
    c_encoded['cloud_usage'] = c_encoded['cloud_usage'].map({False: 0, True: 1})

    # Последовательное левое объединение
    full_dataset = u_cleaned.merge(v_features, on='user_id', how='left')
    full_dataset = full_dataset.merge(a_cleaned, on='user_id', how='left')
    full_dataset = full_dataset.merge(s_encoded, on='user_id', how='left')
    full_dataset = full_dataset.merge(device_df, on='user_id', how='left')
    full_dataset = full_dataset.merge(c_encoded, on='user_id', how='left')

    return full_dataset
