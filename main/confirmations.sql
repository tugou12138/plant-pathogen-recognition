create table confirmations
(
    id        VARCHAR(50) not null
        primary key,
    expire_at INTEGER     not null,
    confirmed BOOLEAN     not null,
    user_id   INTEGER     not null
        references users
);

