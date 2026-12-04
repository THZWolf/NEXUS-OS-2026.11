// Copyright Epic Games, Inc. All Rights Reserved.

#include "pch.h"
#include "Menu.h"
#include "Level.h"
#include "Game.h"
#include "Console.h"
#include "Friends.h"
#include "EosUI.h"
#include "Users.h"
#include "Authentication.h"

FGame::FGame() noexcept(false) :
	FBaseGame()
{
	Menu = std::make_shared<FMenu>(Console);
	Level = std::make_unique<FLevel>();
	CustomInvites = std::make_unique<FCustomInvites>();

	CreateConsoleCommands();
}

FGame::~FGame()
{
}

void FGame::CreateConsoleCommands()
{
	FBaseGame::CreateConsoleCommands();
	if (Console)
	{
		const std::vector<const wchar_t*> ExtraHelpMessageLines =
		{
			L" SIMULATECUSTOMINVITE - simulates an incoming custom invite, debug testing only",
			L" ADDFRIEND <EpicAccountId> - sends a friend invite to the given account id",
			L" FRIENDSTATUS <EpicAccountId> - prints the friend status with the given account id",
		};
		AppendHelpMessageLines(ExtraHelpMessageLines);

		Console->AddCommand(L"ADDFRIEND", [](const std::vector<std::wstring>& args)
		{
			if (args.size() == 1)
			{
				std::string AccountId = FStringUtils::Narrow(args[0]);
				FGame::Get().GetFriends()->AddFriend(FAccountHelpers::EpicAccountIDFromString(AccountId.c_str()));
			}
			else
			{
				FGame::Get().GetConsole()->AddLine(L"Usage: ADDFRIEND <EpicAccountId>");
			}
		});

		Console->AddCommand(L"FRIENDSTATUS", [](const std::vector<std::wstring>& args)
		{
			if (args.size() == 1)
			{
				std::string AccountId = FStringUtils::Narrow(args[0]);
				FGame::Get().GetFriends()->LogFriendStatus(FAccountHelpers::EpicAccountIDFromString(AccountId.c_str()));
			}
			else
			{
				FGame::Get().GetConsole()->AddLine(L"Usage: FRIENDSTATUS <EpicAccountId>");
			}
		});

#if defined(_DEBUG) || defined(_TEST)
		Console->AddCommand(L"SIMULATECUSTOMINVITE", [](const std::vector<std::wstring>& args)
		{
			FGame::Get().GetCustomInvites()->HandleCustomInviteReceived("TEST PAYLOAD", "inviteidINVITEIDinviteid", FAccountHelpers::ProductUserIDFromString("fakeRemoteUser-1234"));
		});

		Console->AddCommand(L"BLOCKFIRSTFRIEND", [](const std::vector<std::wstring>&)
		{
			const std::vector<FFriendData>& FriendData = FGame::Get().GetFriends()->GetFriends();
			if (FriendData.size() > 0)
			{
				const FFriendData& FirstFriend = FriendData[0];
				FGame::Get().GetEosUI()->ShowBlockPlayer(FirstFriend.UserId);
			}
		});

		Console->AddCommand(L"REPORTFIRSTFRIEND", [](const std::vector<std::wstring>&)
		{
			const std::vector<FFriendData>& FriendData = FGame::Get().GetFriends()->GetFriends();
			if (FriendData.size() > 0)
			{
				const FFriendData& FirstFriend = FriendData[0];
				FGame::Get().GetEosUI()->ShowReportPlayer(FirstFriend.UserId);
				FGame::Get().GetEosUI()->ShowFriendsOverlay();
			}
		});

		Console->AddCommand(L"QUERYSTEAMLINKEDEPICACCOUNT", [](const std::vector<std::wstring>& args)
		{
			if (args.size() == 1)
			{
				std::string SteamId = FStringUtils::Narrow(args[0]);
				FGame::Get().GetUsers()->QueryUserInfoByExternalAccount(SteamId);
			}
			else
			{
				FGame::Get().GetConsole()->AddLine(L"Usage: QUERYSTEAMLINKEDEPICACCOUNT <SteamID>");
			}
		});
#endif
	}
}

void FGame::OnGameEvent(const FGameEvent& Event)
{
	CustomInvites->OnGameEvent(Event);
	FBaseGame::OnGameEvent(Event);
}
